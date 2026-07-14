import re
from typing import List, Dict, Any

class RecursiveCharacterChunker:
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", " ", ""]

    def chunk_text(self, text: str) -> List[str]:
        
        if not text:
            return []

        chunks = []
        current_idx = 0
        text_len = len(text)

        while current_idx < text_len:
            end_idx = min(current_idx + self.chunk_size, text_len)
            
            if end_idx < text_len:
                best_split_idx = -1
                for separator in self.separators:
                    search_start = max(current_idx, end_idx - int(self.chunk_size * 0.3))
                    split_pos = text.rfind(separator, search_start, end_idx)
                    if split_pos != -1:
                        best_split_idx = split_pos + len(separator)
                        break
                
                if best_split_idx != -1:
                    end_idx = best_split_idx
            
            chunk = text[current_idx:end_idx].strip()
            if chunk:
                chunks.append(chunk)
            
            current_idx = end_idx - self.chunk_overlap
            if current_idx >= end_idx:
                current_idx = end_idx + 1

        return chunks

class SemanticChunker:
    def __init__(self, target_chunk_size: int = 1000, similarity_threshold: float = 0.75):
        self.target_chunk_size = target_chunk_size
        self.similarity_threshold = similarity_threshold
        self.sentence_regex = re.compile(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?)\s')

    def split_sentences(self, text: str) -> List[str]:
        return [s.strip() for s in self.sentence_regex.split(text) if s.strip()]

    def chunk_text(self, text: str, embedding_model=None) -> List[str]:
        
        sentences = self.split_sentences(text)
        if not sentences:
            return []
            
        if not embedding_model:
            chunks = []
            current_chunk = []
            current_length = 0
            for sentence in sentences:
                sent_len = len(sentence)
                if current_length + sent_len > self.target_chunk_size and current_chunk:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [sentence]
                    current_length = sent_len
                else:
                    current_chunk.append(sentence)
                    current_length += sent_len + 1
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            return chunks

        try:
            embeddings = embedding_model.encode(sentences)
            
            import numpy as np
            chunks = []
            current_chunk = [sentences[0]]
            
            for i in range(1, len(sentences)):
                vec1 = embeddings[i-1]
                vec2 = embeddings[i]
                norm1 = np.linalg.norm(vec1)
                norm2 = np.linalg.norm(vec2)
                
                if norm1 > 0 and norm2 > 0:
                    similarity = np.dot(vec1, vec2) / (norm1 * norm2)
                else:
                    similarity = 0.0
                
                chunk_len = len(" ".join(current_chunk))
                if similarity < self.similarity_threshold or chunk_len + len(sentences[i]) > self.target_chunk_size * 1.5:
                    chunks.append(" ".join(current_chunk))
                    current_chunk = [sentences[i]]
                else:
                    current_chunk.append(sentences[i])
                    
            if current_chunk:
                chunks.append(" ".join(current_chunk))
            return chunks
        except Exception as e:
            return self.chunk_text(text, embedding_model=None)