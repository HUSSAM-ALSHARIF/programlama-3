from neo4j import GraphDatabase

URI = "neo4j://127.0.0.1:7687"   # change if using Aura
AUTH = ("neo4j", "hussam123321")

driver = GraphDatabase.driver(URI, auth=AUTH)

def add_movies(tx):
    query = """
    // === TITANIC ===
    MERGE (t:Movie {title:'Titanic'})
    SET t.released = 1997,
        t.tagline = 'Nothing on Earth could come between them.'

    MERGE (leo:Person {name:'Leonardo DiCaprio'})
    SET leo.born = 1974

    MERGE (kate:Person {name:'Kate Winslet'})
    SET kate.born = 1975

    MERGE (james:Person {name:'James Cameron'})
    SET james.born = 1954

    MERGE (leo)-[:ACTED_IN {roles:['Jack Dawson']}]->(t)
    MERGE (kate)-[:ACTED_IN {roles:['Rose DeWitt Bukater']}]->(t)
    MERGE (james)-[:DIRECTED]->(t)
    MERGE (james)-[:WROTE]->(t)

    // === JOHN WICK ===
    MERGE (jw:Movie {title:'John Wick'})
    SET jw.released = 2014,
        jw.tagline = 'Don’t set him off.'

    MERGE (keanu:Person {name:'Keanu Reeves'})
    SET keanu.born = 1964

    MERGE (nyq:Person {name:'Michael Nyqvist'})
    SET nyq.born = 1960

    MERGE (chad:Person {name:'Chad Stahelski'})
    SET chad.born = 1968

    MERGE (keanu)-[:ACTED_IN {roles:['John Wick']}]->(jw)
    MERGE (nyq)-[:ACTED_IN {roles:['Viggo Tarasov']}]->(jw)
    MERGE (chad)-[:DIRECTED]->(jw)
    """
    tx.run(query)

def main():
    with driver.session(database="neo4j") as session:
        session.execute_write(add_movies)
        print("✅ Movies added successfully")

    driver.close()

if __name__ == "__main__":
    main()
