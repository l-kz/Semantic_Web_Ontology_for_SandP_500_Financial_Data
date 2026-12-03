from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, OWL, XSD
import pandas as pd

# getting protege owl file

g = Graph()
g.parse("ontology_new.owl", format="xml")

ONT = Namespace("http://www.semanticweb.org/lsmkn/ontologies/2026/4/untitled-ontology-6#") 

g.bind("ont", ONT)

# loading csv data
wikidata_df = pd.read_csv("wikidata.csv")
# s&p500
sp500_df = pd.read_csv("s&p500.csv")

# cleaign data colkumns
wikidata_df.columns = [c.strip() for c in wikidata_df.columns]
sp500_df.columns = [c.strip() for c in sp500_df.columns]

# normalise names
def norm(name):
    if pd.isna(name):
        return ""
    name = str(name).lower()
    name = name.replace("inc.", "")
    name = name.replace("inc", "")
    name = name.replace("ltd.", "")
    name = name.replace("corp", "")
    name = name.replace("(class a)", "")
    name = name.replace("(class c)", "")
    return " ".join(name.split()).strip()

def uri_ok(name):
    return "".join(c if c.isalnum() else "_" for c in str(name))

# lookup for the s&p500
sp500_lookup = {}

for _, row in sp500_df.iterrows():
    name = row.get("company") or row.get("Company") or row.get("name")
    if pd.isna(name):
        continue
    sp500_lookup[norm(name)] = row
    
financial_records = {}
count = 0

for _, row in wikidata_df.iterrows():

    company_name = row.get("companyLabel") or row.get("company")
    #wikidata id
    if pd.isna(company_name) or str(company_name).startswith("Q"):
        continue

    key = norm(company_name)
    sp_row = sp500_lookup.get(key)


    # uris
    company_uri = ONT["Company_" + uri_ok(company_name)]
    assert isinstance(company_uri, URIRef)
    if company_name not in financial_records:
        financial_records[company_name] = ONT["FR_" + uri_ok(company_name)]

    fr_uri = financial_records[company_name]

    # core data
    g.add((company_uri, RDF.type, ONT.Company))
    g.add((company_uri, ONT.companyName, Literal(company_name)))

    #employees
    employees = row.get("employees")
    if pd.notna(employees):
        try:
            g.add((company_uri, ONT.numOfEmployees,
                   Literal(int(float(employees)), datatype=XSD.integer)))
        except:
            pass
    #founded year
    founded = row.get("founded")
    if pd.notna(founded):
        try:
            g.add((company_uri, ONT.foundedYear,
                   Literal(int(str(founded)[:4]), datatype=XSD.integer)))
        except:
            pass

    #ceo
    ceo = row.get("ceoLabel")
    if pd.notna(ceo):
        ceo_uri = ONT["Person_" + uri_ok(ceo)]

        g.add((ceo_uri, RDF.type, ONT.CEO))
        g.add((ceo_uri, ONT.personName, Literal(ceo)))
        g.add((company_uri, ONT.hasCEO, ceo_uri))

    #city
    city = row.get("cityLabel")
    if pd.notna(city):
        city_uri = ONT["City_" + uri_ok(city)]

        g.add((city_uri, RDF.type, ONT.City))
        g.add((city_uri, ONT.cityName, Literal(city)))
        g.add((company_uri, ONT.headquarteredIn, city_uri))

    #ficnanciasl records
    g.add((fr_uri, RDF.type, ONT.FinancialRecord))
    g.add((company_uri, ONT.hasFinancialRecord, fr_uri))

    # data integration
    if isinstance(sp_row, pd.Series):

        sector = sp_row.get("sector")
        if pd.notna(sector):
            ind_uri = ONT["Industry_" + uri_ok(sector)]
            g.add((ind_uri, RDF.type, ONT.Industry))
            g.add((company_uri, ONT.operatesInIndustry, ind_uri))

        market_cap = sp_row.get("market_cap_b")
        if pd.notna(market_cap):
            try:
                g.add((fr_uri, ONT.marketCap,
                       Literal(float(market_cap), datatype=XSD.decimal)))
            except:
                pass

        pe = sp_row.get("pe_ratio")
        if pd.notna(pe):
            try:
                g.add((fr_uri, ONT.peRatio,
                       Literal(float(pe), datatype=XSD.decimal)))
            except:
                pass

    count += 1

   
    
# save
g.serialize(destination="populated_ontology.owl", format="xml")

print(f"Done. Populated {count} companies.")
print("Saved as populated_ontology.owl")