import gensim.downloader as api
import csv
from gensim.models import KeyedVectors 

WORD_LIST_FILE = "./archive/words_pos.csv"
SLIM_MODEL_FILE = "./models/my-slim-model.kv"

full_model = api.load("word2vec-google-news-300")

common_words = []
try:
    with open(WORD_LIST_FILE, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        
        try:
            header = next(reader)
            for row in reader:
                common_words.append(row[1].lower())
        except StopIteration:
            print("Error: CSV file seems to be empty.")
        except IndexError:
            print("Error: A row in the CSV was not formatted correctly.")
            
except FileNotFoundError:
    print(f"Error: Could not find the file {WORD_LIST_FILE}")
    exit()

print(f"Found {len(common_words)} words in your CSV file.")

slim_model = KeyedVectors(vector_size=300)

words_added = []

for word in common_words:
    if word in full_model:
        words_added.append(word)

if not words_added:
    print("Error: No valid words from your list were found in the Google News model.")
else:
    slim_model.add_vectors(words_added, full_model[words_added])

slim_model.save(SLIM_MODEL_FILE)
