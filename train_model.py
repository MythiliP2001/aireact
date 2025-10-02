import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
import pickle

df = pd.read_csv('sample_feedback.csv')
X = df['comment']
y = df['sentiment']

pipeline = Pipeline([
    ('vectorizer', CountVectorizer()),
    ('classifier', MultinomialNB())
])

pipeline.fit(X, y)

with open('sentiment_model.pkl', 'wb') as f:
    pickle.dump(pipeline, f)