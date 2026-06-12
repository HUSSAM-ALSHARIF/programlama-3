# -*- coding: utf-8 -*-
from neo4j import GraphDatabase
from abc import ABC, abstractmethod
import json
import os


class BaseDatabase(ABC):
    """Veritabanı işlemleri için temel sınıf"""
    
    def __init__(self, uri, user, password):
        self.driver = None
        self._connect(uri, user, password)
    
    def _connect(self, uri, user, password):
        try:
            self.driver = GraphDatabase.driver(uri, auth=(user, password))
            self.driver.verify_connectivity()
        except Exception as e:
            raise ConnectionError(f"Veritabanına bağlanılamadı: {e}")
    
    def close(self):
        if self.driver:
            self.driver.close()
    
    def _run_query(self, query, **params):
        """Sorgu çalıştır ve sonuçları döndür"""
        with self.driver.session() as session:
            result = session.run(query, **params)
            return list(result)
    
    @abstractmethod
    def search(self, keyword):
        """Alt sınıflar implement etmeli"""
        pass
    
    @abstractmethod
    def get_details(self, identifier):
        """Alt sınıflar implement etmeli"""
        pass


class MovieDatabase(BaseDatabase):
    """Film veritabanı işlemleri"""
    
    def search(self, keyword):
        """Film ara - başlıkta kelime geçen filmleri bul"""
        if not keyword or not keyword.strip():
            return []
        
        query = """
        MATCH (m:Movie)
        WHERE toLower(m.title) CONTAINS toLower($keyword)
        RETURN m.title AS title, m.released AS year
        ORDER BY m.released DESC
        """
        results = self._run_query(query, keyword=keyword.strip())
        return [{"title": r["title"], "year": r["year"]} for r in results]
    
    # Alias - eski kod uyumluluğu için
    def search_movies(self, keyword):
        return self.search(keyword)

    def get_details(self, title):
        """Film detaylarını getir - yönetmenler ve oyuncular dahil"""
        query = """
        MATCH (m:Movie {title: $title})
        OPTIONAL MATCH (d:Person)-[:DIRECTED]->(m)
        OPTIONAL MATCH (a:Person)-[:ACTED_IN]->(m)
        RETURN m.title AS title, 
               m.released AS year, 
               m.tagline AS tagline,
               collect(DISTINCT d.name) AS directors,
               collect(DISTINCT a.name)[0..5] AS actors
        """
        results = self._run_query(query, title=title)
        if results:
            record = results[0]
            return {
                "title": record["title"],
                "year": record["year"],
                "tagline": record["tagline"],
                "directors": [d for d in record["directors"] if d],
                "actors": record["actors"]
            }
        return None
    
    # Alias
    def get_movie_details(self, title):
        return self.get_details(title)
    
    def export_graph_json(self, title):
        """Film grafını JSON olarak export et"""
        query = """
        MATCH (m:Movie {title: $title})
        OPTIONAL MATCH (d:Person)-[:DIRECTED]->(m)
        OPTIONAL MATCH (a:Person)-[:ACTED_IN]->(m)
        RETURN m, collect(DISTINCT {person: d, rel: 'DIRECTED'}) AS directors,
               collect(DISTINCT {person: a, rel: 'ACTED_IN'}) AS actors
        """
        results = self._run_query(query, title=title)
        
        if not results:
            return None
        
        record = results[0]
        nodes = []
        relationships = []
        node_ids = set()
        
        # Film node
        movie = record["m"]
        movie_id = f"movie_{title}"
        nodes.append({
            "id": movie_id,
            "label": "Movie",
            "properties": {
                "title": movie["title"],
                "released": movie["released"],
                "tagline": movie.get("tagline", "")
            }
        })
        node_ids.add(movie_id)
        
        # Yönetmenler ve oyuncuları ekle
        for item in record["directors"] + record["actors"]:
            if item["person"]:
                person = item["person"]
                person_id = f"person_{person['name']}"
                if person_id not in node_ids:
                    nodes.append({
                        "id": person_id,
                        "label": "Person",
                        "properties": {"name": person["name"]}
                    })
                    node_ids.add(person_id)
                relationships.append({
                    "from": person_id,
                    "to": movie_id,
                    "type": item["rel"]
                })
        
        return {"nodes": nodes, "relationships": relationships}
    
    def save_graph_json(self, title):
        """Graf verisini exports/graph.json dosyasına kaydet"""
        graph_data = self.export_graph_json(title)
        if not graph_data:
            return False
        
        os.makedirs("exports", exist_ok=True)
        with open("exports/graph.json", "w", encoding="utf-8") as f:
            json.dump(graph_data, f, ensure_ascii=False, indent=2)
        return True
