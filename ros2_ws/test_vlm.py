from transformers import pipeline
from PIL import Image
import requests

print("⏳ Chargement du modèle VLM (OWL-ViT)... Cela peut prendre 1 minute la première fois.")
# On initialise le détecteur Zero-Shot
detector = pipeline(task="zero-shot-object-detection", model="google/owlvit-base-patch32")

# On télécharge une image test classique d'internet (deux chats et des télécommandes)
url = "http://images.cocodataset.org/val2017/000000039769.jpg"
image = Image.open(requests.get(url, stream=True).raw)

# 🎯 Le fameux "Prompt" en langage naturel
objets_a_trouver = ["cat", "remote control"]
print(f"🔍 Recherche des objets : {objets_a_trouver}")

# L'inférence (La boîte noire fait son travail)
predictions = detector(image, candidate_labels=objets_a_trouver)

print("\n✅ Résultats trouvés :")
for pred in predictions:
    box = pred['box']
    # On affiche l'objet trouvé, son score de confiance, et les coordonnées de la Bounding Box 2D
    print(f"- Objet: {pred['label']} | Score: {round(pred['score'], 3)} | Boîte [xmin, ymin, xmax, ymax]: [{box['xmin']}, {box['ymin']}, {box['xmax']}, {box['ymax']}]")