def create_retriever(vector_store, settings):

    retriever = vector_store.as_retriever(
        search_type="similarity",
        search_kwargs={"k": settings.retrieval_k}
    )

    return retriever