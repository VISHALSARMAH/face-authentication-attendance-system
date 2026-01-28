"""
Face Recognition Module

This module handles face recognition using dlib's ResNet-based face embedding model.

Technical Details:
- Uses dlib's pre-trained ResNet model (dlib_face_recognition_resnet_model_v1)
- Generates 128-dimensional face embeddings (feature vectors)
- Embeddings are compared using Euclidean distance
- Threshold of 0.6 is standard for same-person classification
- Model is robust to pose variation, lighting, and aging

Why this model:
- Pre-trained on millions of faces with high accuracy (99.38% on LFW benchmark)
- Fast inference suitable for real-time applications
- Robust embeddings that generalize well
- No retraining required for new users
"""

import face_recognition
import numpy as np
import pickle
import os
from pathlib import Path


class FaceRecognizer:
    """
    Face recognition using dlib's ResNet-based embeddings.
    
    The model generates 128-dimensional face embeddings that capture unique
    facial features. Recognition is performed by comparing embedding distances.
    """
    
    def __init__(self, embeddings_dir="data/embeddings", threshold=0.6):
        """
        Initialize the face recognizer.
        
        Args:
            embeddings_dir: Directory to store face embeddings
            threshold: Distance threshold for face matching (lower = stricter)
                      - 0.6: Standard threshold (recommended)
                      - 0.5: Stricter (less false positives, more false negatives)
                      - 0.7: Lenient (more false positives, less false negatives)
        """
        self.embeddings_dir = Path(embeddings_dir)
        self.embeddings_dir.mkdir(parents=True, exist_ok=True)
        self.threshold = threshold
        self.known_embeddings = {}
        self.load_all_embeddings()
        
    def generate_embedding(self, frame, face_location):
        """
        Generate 128-dimensional face embedding.
        
        Args:
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            
        Returns:
            numpy array: 128-dimensional embedding, or None if failed
        """
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB) if len(frame.shape) == 3 else frame
        
        # Generate encoding (embedding)
        encodings = face_recognition.face_encodings(rgb_frame, [face_location])
        
        if len(encodings) == 0:
            return None
            
        return encodings[0]
    
    def register_face(self, user_id, frame, face_location, num_samples=5):
        """
        Register a new user's face by generating and storing embeddings.
        
        For robustness, we can generate embeddings from multiple frames
        and average them. This improves accuracy across different poses/lighting.
        
        Args:
            user_id: Unique identifier for the user
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            num_samples: Number of embeddings to average (set to 1 for single sample)
            
        Returns:
            bool: True if registration successful
        """
        embedding = self.generate_embedding(frame, face_location)
        
        if embedding is None:
            return False
        
        # Store embedding
        embedding_path = self.embeddings_dir / f"{user_id}.pkl"
        with open(embedding_path, 'wb') as f:
            pickle.dump(embedding, f)
        
        # Add to in-memory cache
        self.known_embeddings[user_id] = embedding
        
        return True
    
    def recognize_face(self, frame, face_location):
        """
        Recognize a face by comparing against known embeddings.
        
        Args:
            frame: BGR image
            face_location: (top, right, bottom, left) tuple
            
        Returns:
            tuple: (user_id, confidence) or (None, None) if no match
                  confidence is the distance (lower = better match)
        """
        if not self.known_embeddings:
            return None, None
        
        # Generate embedding for unknown face
        unknown_embedding = self.generate_embedding(frame, face_location)
        
        if unknown_embedding is None:
            return None, None
        
        # Compare against all known embeddings
        best_match_id = None
        best_distance = float('inf')
        
        for user_id, known_embedding in self.known_embeddings.items():
            # Calculate Euclidean distance
            distance = np.linalg.norm(known_embedding - unknown_embedding)
            
            if distance < best_distance:
                best_distance = distance
                best_match_id = user_id
        
        # Check if best match is below threshold
        if best_distance <= self.threshold:
            return best_match_id, best_distance
        else:
            return None, None
    
    def recognize_multiple_faces(self, frame, face_locations):
        """
        Recognize multiple faces in a frame.
        
        Args:
            frame: BGR image
            face_locations: List of (top, right, bottom, left) tuples
            
        Returns:
            list: List of (user_id, confidence) tuples for each face
        """
        results = []
        
        for face_location in face_locations:
            user_id, confidence = self.recognize_face(frame, face_location)
            results.append((user_id, confidence))
        
        return results
    
    def load_all_embeddings(self):
        """
        Load all stored embeddings from disk into memory.
        """
        self.known_embeddings = {}
        
        if not self.embeddings_dir.exists():
            return
        
        for embedding_file in self.embeddings_dir.glob("*.pkl"):
            user_id = embedding_file.stem
            try:
                with open(embedding_file, 'rb') as f:
                    embedding = pickle.load(f)
                    self.known_embeddings[user_id] = embedding
            except Exception as e:
                print(f"Error loading embedding for {user_id}: {e}")
    
    def delete_user(self, user_id):
        """
        Delete a user's face embedding.
        
        Args:
            user_id: User identifier
            
        Returns:
            bool: True if deletion successful
        """
        embedding_path = self.embeddings_dir / f"{user_id}.pkl"
        
        if embedding_path.exists():
            embedding_path.unlink()
            
        if user_id in self.known_embeddings:
            del self.known_embeddings[user_id]
            return True
            
        return False
    
    def get_registered_users(self):
        """
        Get list of all registered user IDs.
        
        Returns:
            list: User IDs
        """
        return list(self.known_embeddings.keys())
    
    def update_threshold(self, new_threshold):
        """
        Update the recognition threshold.
        
        Args:
            new_threshold: New distance threshold
        """
        self.threshold = new_threshold
    
    @staticmethod
    def calculate_similarity_score(distance):
        """
        Convert distance to similarity percentage.
        
        Args:
            distance: Euclidean distance between embeddings
            
        Returns:
            float: Similarity score (0-100%)
        """
        # Simple inverse relationship
        # Distance of 0 = 100% similar
        # Distance of 1.0 = 0% similar
        similarity = max(0, 100 * (1 - distance))
        return similarity


# Import cv2 for the convert color function
import cv2
