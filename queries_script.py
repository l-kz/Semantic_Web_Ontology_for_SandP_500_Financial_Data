from rdflib import Graph
g = Graph()
g.parse("populated_ontology.owl", format="xml")
ONT = "http://www.semanticweb.org/lsmkn/ontologies/2026/4/untitled-ontology-6#"
print("ontology:", len(g), "triples")

# list all companies
def list_companies():
    query = f"""
    PREFIX ont: <{ONT}>
    SELECT ?name ?employees ?marketCap
    WHERE {{
        ?c a ont:Company ;
           ont:companyName ?name .
        OPTIONAL {{ ?c ont:numOfEmployees ?employees }}
        OPTIONAL {{ ?c ont:hasFinancialRecord ?fr .
                    ?fr ont:marketCap ?marketCap }}
    }}
    """

    for row in g.query(query):
        print(row)

# profit ranking
# market cap/pe ratio
def rank_companies():
    query = f"""
    PREFIX ont: <{ONT}>
    SELECT ?name ?marketCap ?pe
           (xsd:decimal(?marketCap) / xsd:decimal(?pe) AS ?score)
    WHERE {{
        ?c a ont:Company ;
           ont:companyName ?name ;
           ont:hasFinancialRecord ?fr .
        ?fr ont:marketCap ?marketCap ;
            ont:peRatio ?pe .
        FILTER(?pe > 0)
    }}
    ORDER BY DESC(?score)
    LIMIT 10
    """

    for row in g.query(query):
        print(row)

# group by industry
def by_industry():
    query = f"""
    PREFIX ont: <{ONT}>
    SELECT ?industry ?name
    WHERE {{
        ?c a ont:Company ;
           ont:companyName ?name ;
           ont:operatesInIndustry ?ind .
        BIND(STRAFTER(STR(?ind), "#") AS ?industry)
    }}
    ORDER BY ?industry
    """

    for row in g.query(query):
        print(row)

list_companies()
print("\n--- RANKING ---\n")
rank_companies()
print("\n--- INDUSTRY ---\n")
by_industry()