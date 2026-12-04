from dataclasses import dataclass
from typing import Callable, Any


@dataclass
class Agent:
    name: str
    responsibility: str
    handler: Callable[..., Any]


class AgentManager:
    def __init__(self) -> None:
        self.agents: dict[str, Agent] = {}

    def register(self, name: str, responsibility: str, handler: Callable[..., Any]) -> None:
        self.agents[name] = Agent(name, responsibility, handler)

    def get(self, name: str) -> Agent:
        if name not in self.agents:
            raise KeyError(f"Unknown agent: {name}")
        return self.agents[name]

    async def execute(self, name: str, *args, **kwargs) -> Any:
        result = self.agents[name].handler(*args, **kwargs)
        if hasattr(result, "__await__"):
            return await result
        return result

    def list(self) -> list[dict]:
        return [
            {"name": agent.name, "responsibility": agent.responsibility}
            for agent in self.agents.values()
        ]


agents = AgentManager()
