"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph: conversation, counts, and results."""
    conversation: list  # list of Content objects
    ai_calls: int
    steps: list
    tool_results: list
    input_tokens: int
    output_tokens: int
    total_tokens: int


async def _model_step_async(state: AgentState, session: ClientSession, tools: list) -> AgentState:
    """Call the AI model, update conversation and counts."""
    result = await call_model(state["conversation"], tools)
    
    state["ai_calls"] += 1
    state["conversation"].append(result["content"])
    state["steps"].append(ai_step(state["ai_calls"], result))
    state["input_tokens"] += result["usage_metadata"]["input_tokens"]
    state["output_tokens"] += result["usage_metadata"]["output_tokens"]
    state["total_tokens"] += result["usage_metadata"]["total_tokens"]
    
    return state


async def _tool_step_async(state: AgentState, session: ClientSession, asker_id: str) -> AgentState:
    """Call all requested tools, update conversation and results."""
    # Get the model's last message
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    # Call each tool
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args or {}, asker_id)
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            result = e
            state["tool_results"].append({"name": call.name, "data": e})
        
        seconds = round(time.time() - start, 2)
        state["steps"].append(tool_step(call.name, result, seconds))
        calls_and_results.append((call, result))
    
    # Add tool results to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    return state


def _route_after_model(state: AgentState) -> str:
    """Decide where to go after the model step: tool step, or end."""
    last_content = state["conversation"][-1]
    
    # Check if model gave a text answer (not just tool calls)
    has_text = any(part.text for part in last_content.parts if part.text and not getattr(part, "thought", None))
    if has_text:
        return END
    
    # Check if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Otherwise, continue to tool step
    return "tool_step"


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Get available tools
    tools = await list_tools(session)
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes - wrap async functions to pass session, tools, asker_id
    async def model_node(state):
        return await _model_step_async(state, session, tools)
    
    async def tool_node(state):
        return await _tool_step_async(state, session, asker_id)
    
    graph.add_node("model_step", model_node)
    graph.add_node("tool_step", tool_node)
    
    # Add edges
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", _route_after_model)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Extract final reply text
    reply = ""
    if final_state["conversation"]:
        last_content = final_state["conversation"][-1]
        if last_content.role == "model":
            reply = "".join(part.text for part in last_content.parts if part.text and not getattr(part, "thought", None)).strip()
    
    return {
        "reply": reply,
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
