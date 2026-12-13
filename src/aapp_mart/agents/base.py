"""Base implementation for MART agents."""

from abc import ABC, abstractmethod
from threading import RLock
from typing import Any, Mapping

from aapp_mart.mart.behavior import AgentBehaviorResult, AgentContext
from aapp_mart.mart.state import AgentState


class BaseAgent(ABC):
    """Provide the common lifecycle for MART agents."""

    __test__ = False

    def __init__(self, agent_id: str) -> None:
        """Initialize an agent with a unique identifier."""
        if not agent_id.strip():
            raise ValueError("Agent ID cannot be empty.")

        self._agent_id = agent_id
        self._state = AgentState.IDLE
        self._lock = RLock()

    @property
    def agent_id(self) -> str:
        """Return the agent identifier."""
        return self._agent_id

    @property
    def state(self) -> AgentState:
        """Return the current agent state."""
        with self._lock:
            return self._state

    def execute(
        self,
        context: AgentContext,
    ) -> AgentBehaviorResult:
        """Execute the agent behavior using the supplied context."""
        if context.agent_id != self._agent_id:
            raise ValueError("Agent context identifier does not match the agent identifier.")

        with self._lock:
            self._state = AgentState.RUNNING

            try:
                output = self._execute(context)

                self._state = AgentState.COMPLETED

                return AgentBehaviorResult(
                    agent_id=self._agent_id,
                    state=self._state,
                    output=output,
                )

            except Exception:
                self._state = AgentState.FAILED
                raise

    @abstractmethod
    def _execute(
        self,
        context: AgentContext,
    ) -> Mapping[str, Any]:
        """Implement the actual behavior of the concrete agent.

        Concrete agents must implement their own execution logic.
        This method must not report success without performing the
        configured behavior.
        """
        raise NotImplementedError
