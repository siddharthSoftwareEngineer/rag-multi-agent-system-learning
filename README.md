# docker run -p 6333:6333 qdrant/qdrant

# docker run -p 6333:6333 \
  -v $(pwd)/app/qdrant_storage:/qdrant/storage \
  qdrant/qdrant

# Run stremlint : streamlit run app/ui/app.py