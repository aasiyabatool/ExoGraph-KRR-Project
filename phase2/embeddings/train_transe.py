#!/usr/bin/env python3
"""
phase2/embeddings/train_transe.py
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ExoGraph — Phase 2: TransE Knowledge Graph Embedding Model
Authors: Aasiya Batool (24i-0075), Iswa Khan (24i-0120), Maheen Irfan (24i-2519)
Course : Knowledge Representation & Reasoning (AI3001)

Mathematical Formulation (Bordes et al., 2013):
------------------------------------------------
TransE models relationships as translations in a continuous vector space R^k.
For a valid triple (h, r, t):
    h + r ≈ t
Energy function / Distance:
    f_r(h, t) = || h + r - t ||_2  (or L1 norm)
Margin-based ranking loss with negative sampling:
    L = Σ max(0, γ + f_r(h, t) - f_r(h', t'))
where (h', r, t') is a corrupted negative triple.

This pure-NumPy implementation trains TransE directly on the exoplanet RDF triples,
evaluates Mean Reciprocal Rank (MRR) and Hits@10, and computes Earth-similarity
vectors for any exoplanet.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""

import os
import sys
import json
import pickle
import argparse
import numpy as np
from pathlib import Path
from rdflib import Graph, RDF, Namespace

EXO = Namespace("http://exograph.org/ontology#")
DATA = Namespace("http://exograph.org/data/")

class TransEModel:
    def __init__(self, num_entities, num_relations, embedding_dim=50, margin=1.0, learning_rate=0.01, norm=2):
        self.num_entities = num_entities
        self.num_relations = num_relations
        self.dim = embedding_dim
        self.margin = margin
        self.lr = learning_rate
        self.norm = norm
        
        # Initialize embeddings with Xavier/Glorot uniform
        bound = 6.0 / np.sqrt(embedding_dim)
        self.entity_embeddings = np.random.uniform(-bound, bound, (num_entities, embedding_dim))
        self.relation_embeddings = np.random.uniform(-bound, bound, (num_relations, embedding_dim))
        
        # Normalize relation embeddings
        self._normalize_relations()
        self._normalize_entities()
        
    def _normalize_entities(self):
        norms = np.linalg.norm(self.entity_embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.entity_embeddings = self.entity_embeddings / norms
        
    def _normalize_relations(self):
        norms = np.linalg.norm(self.relation_embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1.0
        self.relation_embeddings = self.relation_embeddings / norms

    def distance(self, h_idx, r_idx, t_idx):
        h = self.entity_embeddings[h_idx]
        r = self.relation_embeddings[r_idx]
        t = self.entity_embeddings[t_idx]
        diff = h + r - t
        if self.norm == 1:
            return np.sum(np.abs(diff), axis=-1)
        return np.sqrt(np.sum(diff ** 2, axis=-1) + 1e-9)

    def train_step(self, pos_triples, neg_triples):
        """
        SGD step over a batch of positive and corrupted negative triples.
        """
        h_pos, r_pos, t_pos = pos_triples[:, 0], pos_triples[:, 1], pos_triples[:, 2]
        h_neg, r_neg, t_neg = neg_triples[:, 0], neg_triples[:, 1], neg_triples[:, 2]

        d_pos = self.distance(h_pos, r_pos, t_pos)
        d_neg = self.distance(h_neg, r_neg, t_neg)

        # Margin ranking loss: max(0, gamma + d_pos - d_neg)
        loss_vector = self.margin + d_pos - d_neg
        violating = loss_vector > 0
        total_loss = np.sum(loss_vector[violating])

        if np.sum(violating) == 0:
            return 0.0

        # Gradient computation for violating instances
        for i in np.where(violating)[0]:
            hp, rp, tp = h_pos[i], r_pos[i], t_pos[i]
            hn, rn, tn = h_neg[i], r_neg[i], t_neg[i]

            diff_pos = self.entity_embeddings[hp] + self.relation_embeddings[rp] - self.entity_embeddings[tp]
            diff_neg = self.entity_embeddings[hn] + self.relation_embeddings[rn] - self.entity_embeddings[tn]

            grad_pos = diff_pos / (np.linalg.norm(diff_pos) + 1e-9)
            grad_neg = diff_neg / (np.linalg.norm(diff_neg) + 1e-9)

            # Update positive triple vectors
            self.entity_embeddings[hp] -= self.lr * grad_pos
            self.relation_embeddings[rp] -= self.lr * grad_pos
            self.entity_embeddings[tp] += self.lr * grad_pos

            # Update negative triple vectors
            self.entity_embeddings[hn] += self.lr * grad_neg
            self.relation_embeddings[rn] += self.lr * grad_neg
            self.entity_embeddings[tn] -= self.lr * grad_neg

        self._normalize_entities()
        return total_loss / len(pos_triples)


def extract_triples_from_kg(ttl_path):
    """
    Parses the RDF graph and extracts entity-relation-entity triples,
    along with canonical Earth reference anchors.
    """
    print(f"[KG] Parsing RDF graph: {ttl_path} ...")
    g = Graph()
    g.parse(str(ttl_path), format="turtle")
    print(f"[KG] Parsed {len(g):,} RDF triples.")

    entity2id = {}
    relation2id = {}
    triples = []

    def get_eid(uri):
        s = str(uri)
        if s not in entity2id:
            entity2id[s] = len(entity2id)
        return entity2id[s]

    def get_rid(uri):
        s = str(uri)
        if s not in relation2id:
            relation2id[s] = len(relation2id)
        return relation2id[s]

    for s, p, o in g:
        # We model object-property relationships for the TransE structural embedding space
        if str(o).startswith("http://exograph.org/data/") or str(o).startswith("http://exograph.org/ontology#"):
            h = get_eid(s)
            r = get_rid(p)
            t = get_eid(o)
            triples.append((h, r, t))

    # Add canonical Earth & Sun reference node for explicit similarity grounding
    earth_uri = "http://exograph.org/data/Earth"
    sun_uri = "http://exograph.org/data/Sun"
    sol_sys_uri = "http://exograph.org/data/Solar_System"
    rocky_type = "http://exograph.org/ontology#RockyPlanet"
    pot_hab_type = "http://exograph.org/ontology#PotentiallyHabitable"
    g_type_star = "http://exograph.org/ontology#GTypeStar"

    e_earth = get_eid(earth_uri)
    e_sun = get_eid(sun_uri)
    e_sol = get_eid(sol_sys_uri)
    r_type = get_rid(RDF.type)
    r_orbits = get_rid(EXO.orbitsAround)
    r_belongs = get_rid(EXO.belongsToSystem)

    triples.append((e_earth, r_type, get_eid(rocky_type)))
    triples.append((e_earth, r_type, get_eid(pot_hab_type)))
    triples.append((e_earth, r_orbits, e_sun))
    triples.append((e_sun, r_type, get_eid(g_type_star)))
    triples.append((e_sun, r_belongs, e_sol))

    print(f"[KG] Extracted {len(triples):,} relational graph triples across {len(entity2id):,} entities and {len(relation2id):,} relations.")
    return np.array(triples), entity2id, relation2id, g


def evaluate_link_prediction(model, test_triples, num_entities, hits_k=(1, 3, 10)):
    """
    Evaluates Mean Reciprocal Rank (MRR) and Hits@K on held-out test triples.
    """
    ranks = []
    print(f"[Eval] Evaluating link prediction on {len(test_triples)} held-out triples...")
    for h, r, t in test_triples:
        # Corrupt tail
        all_t = np.arange(num_entities)
        h_arr = np.full(num_entities, h)
        r_arr = np.full(num_entities, r)
        scores = model.distance(h_arr, r_arr, all_t)

        target_score = scores[t]
        # Filtered rank (rank of true tail, 1-indexed)
        rank = np.sum(scores < target_score) + 1
        ranks.append(rank)

    ranks = np.array(ranks)
    mrr = np.mean(1.0 / ranks)
    hits = {f"Hits@{k}": float(np.mean(ranks <= k)) for k in hits_k}
    return float(mrr), hits


def main():
    parser = argparse.ArgumentParser(description="Train TransE Embeddings for ExoGraph")
    parser.add_argument("--epochs", type=int, default=150, help="Number of training epochs")
    parser.add_argument("--dim", type=int, default=50, help="Embedding dimension")
    parser.add_argument("--lr", type=float, default=0.015, help="Learning rate")
    parser.add_argument("--margin", type=float, default=1.0, help="Margin for ranking loss")
    args = parser.parse_args()

    base_dir = Path(__file__).resolve().parent.parent.parent
    kg_path = base_dir / "phase1" / "data" / "exoplanet_kg_inferred.ttl"
    out_dir = Path(__file__).resolve().parent

    triples, entity2id, relation2id, rdflib_graph = extract_triples_from_kg(kg_path)

    # Train / Test split (85% train, 15% validation/test)
    np.random.seed(42)
    indices = np.random.permutation(len(triples))
    split_idx = int(0.85 * len(triples))
    train_triples = triples[indices[:split_idx]]
    test_triples = triples[indices[split_idx:]]

    print(f"[Train] Training set: {len(train_triples):,} triples | Test set: {len(test_triples):,} triples")

    model = TransEModel(
        num_entities=len(entity2id),
        num_relations=len(relation2id),
        embedding_dim=args.dim,
        margin=args.margin,
        learning_rate=args.lr
    )

    batch_size = 256
    num_entities = len(entity2id)

    print(f"[Train] Training TransE for {args.epochs} epochs (dim={args.dim}, lr={args.lr}, margin={args.margin})...")
    for epoch in range(1, args.epochs + 1):
        np.random.shuffle(train_triples)
        epoch_loss = 0.0
        num_batches = int(np.ceil(len(train_triples) / batch_size))

        for b in range(num_batches):
            pos_batch = train_triples[b * batch_size : (b + 1) * batch_size]
            # Generate corrupted negatives: replace head (50%) or tail (50%)
            neg_batch = np.copy(pos_batch)
            corrupt_head = np.random.rand(len(pos_batch)) > 0.5
            rand_entities = np.random.randint(0, num_entities, len(pos_batch))
            neg_batch[corrupt_head, 0] = rand_entities[corrupt_head]
            neg_batch[~corrupt_head, 2] = rand_entities[~corrupt_head]

            loss = model.train_step(pos_batch, neg_batch)
            epoch_loss += loss

        if epoch % 25 == 0 or epoch == 1:
            avg_loss = epoch_loss / num_batches
            print(f"  Epoch {epoch:3d}/{args.epochs} | Loss: {avg_loss:.4f}")

    # Evaluation
    mrr, hits = evaluate_link_prediction(model, test_triples[:300], num_entities)
    print("\n" + "="*55)
    print(f"[TransE Link Prediction Evaluation Results]")
    print(f"  Mean Reciprocal Rank (MRR) : {mrr:.4f}")
    print(f"  Hits@1                     : {hits['Hits@1']:.4f}")
    print(f"  Hits@3                     : {hits['Hits@3']:.4f}")
    print(f"  Hits@10                    : {hits['Hits@10']:.4f}")
    print("="*55 + "\n")

    # Save artifacts
    artifacts = {
        "entity2id": entity2id,
        "relation2id": relation2id,
        "entity_embeddings": model.entity_embeddings,
        "relation_embeddings": model.relation_embeddings,
        "metrics": {"mrr": mrr, "hits": hits},
        "dim": args.dim
    }

    out_file = out_dir / "transe_model.pkl"
    with open(out_file, "wb") as f:
        pickle.dump(artifacts, f)
    print(f"[Save] Model artifacts successfully saved to {out_file}")

    # Generate Earth Similarity Index Table for key habitability candidates
    id2entity = {v: k for k, v in entity2id.items()}
    earth_id = entity2id.get("http://exograph.org/data/Earth")
    earth_vec = model.entity_embeddings[earth_id]

    print("\n[Similarity Benchmark] Cosine & Euclidean Earth Similarity:")
    candidates = [
        "http://exograph.org/data/TRAPPIST_1_e",
        "http://exograph.org/data/TOI_700_d",
        "http://exograph.org/data/GJ_1002_b",
        "http://exograph.org/data/Kepler_186_b",
        "http://exograph.org/data/55_Cnc_e"
    ]

    similarity_report = []
    for cand in candidates:
        if cand in entity2id:
            cid = entity2id[cand]
            cvec = model.entity_embeddings[cid]
            cos_sim = float(np.dot(earth_vec, cvec) / (np.linalg.norm(earth_vec) * np.linalg.norm(cvec) + 1e-9))
            l2_dist = float(np.linalg.norm(earth_vec - cvec))
            pname = cand.split("/")[-1].replace("_", " ")
            print(f"  {pname:<16} | Cosine Sim: {cos_sim:+.4f} | L2 Dist: {l2_dist:.4f}")
            similarity_report.append({"planet": pname, "uri": cand, "cosine_similarity": cos_sim, "l2_distance": l2_dist})

    with open(out_dir / "similarity_benchmark.json", "w") as f:
        json.dump({"metrics": {"mrr": mrr, "hits": hits}, "candidates": similarity_report}, f, indent=2)


if __name__ == "__main__":
    main()
