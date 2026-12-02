
from graph import graph


def run_agent(message, config):
    result = graph.invoke(
        {"message": message},
        config
    )

    return result
