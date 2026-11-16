from sklearn.feature_extraction.text import CountVectorizer
document=[
    "I love pizza",
    "I love pasta",
    "Pizza is best",
    "Pasta is great"]

vectorixer=CountVectorizer()
X=vectorixer.fit_transform(document)
print("Vocabulary :",vectorixer.get_feature_names_out())
print("\nBow matrix :\n",X.toarray())