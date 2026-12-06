"""TODO: discover and load Markdown (PDF optional), preserving source metadata."""

from langchain_community.document_loaders import DirectoryLoader, TextLoader

def load_knowledge_base(directory):

    loader = DirectoryLoader(
        directory,
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )

    return loader.load()