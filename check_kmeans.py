
import joblib

model = joblib.load("models/kmeans_model.pkl")

print("Model Type:", type(model))
print("\nModel Details:")
print(model)

if hasattr(model, "get_params"):
    print("\nModel Parameters:")
    print(model.get_params())

if hasattr(model, "cluster_centers_"):
    print("\nCluster Centers:")
    print(model.cluster_centers_)

if hasattr(model, "n_clusters"):
    print("\nNumber of Clusters:", model.n_clusters)
