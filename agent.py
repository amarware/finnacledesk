"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state as it loops between model and tools."""
    conversation: Annotated[list[types.Content], operator.add]
    steps: Annotated[list[dict], operator.add]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: Annotated[list[dict], operator.add]
    reply: str


async def model_step(state: State, session: ClientSession, asker_id: str) -> dict:
    """Call the AI model with the conversation so far and available tools."""
    tools = await list_tools(session)
    result = await call_model(state["conversation"], tools)
    
    # Extract what we need
    content = result["content"]
    text = result["text"]
    usage = result["usage_metadata"]
    
    # Update state
    return {
        "conversation": [content],
        "ai_calls": state["ai_calls"] + 1,
        "input_tokens": state["input_tokens"] + usage["input_tokens"],
        "output_tokens": state["output_tokens"] + usage["output_tokens"],
        "total_tokens": state["total_tokens"] + usage["total_tokens"],
        "steps": [ai_step(state["ai_calls"] + 1, result)],
        "reply": text,
    }


async def tool_step_node(state: State, session: ClientSession, asker_id: str) -> dict:
    """Call each tool the model requested and record the results."""
    # Get the last message (the model's reply with tool calls)
    last_content = state["conversation"][-1]
    tool_calls = [part.function_call for part in last_content.parts if part.function_call]
    
    calls_and_results = []
    steps = []
    tool_results = []
    
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, dict(call.args), asker_id)
            calls_and_results.append((call, result))
            tool_results.append({"name": call.name, "data": result})
        except Exception as e:
            calls_and_results.append((call, e))
            result = e
        
        seconds = round(time.time() - start, 2)
        steps.append(tool_step(call.name, result, seconds))
    
    # Create the tool reply message for Gemini
    tool_reply_content = tool_reply(calls_and_results)
    
    return {
        "conversation": [tool_reply_content],
        "steps": steps,
        "tool_results": tool_results,
    }


def routing_edge(state: State) -> str:
    """Route to tool_step if tools were requested and we haven't hit the limit, otherwise END."""
    # Check the AI call limit first
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # Check if the last message has tool calls
    last_content = state["conversation"][-1]
    has_tool_calls = any(part.function_call for part in last_content.parts if hasattr(part, 'function_call'))
    
    if has_tool_calls:
        return "tool_step"
    
    return END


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
    # Create closures that bind session and asker_id
    async def model_node(state: State) -> dict:
        return await model_step(state, session, asker_id)
    
    async def tool_node(state: State) -> dict:
        return await tool_step_node(state, session, asker_id)
    
    # Build the graph
    graph = StateGraph(State)
    graph.add_node("model_step", model_node)
    graph.add_node("tool_step", tool_node)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", routing_edge)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    
    initial_state = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
    }
    
    final_state = await app.ainvoke(initial_state)
    
    # Return the required dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
