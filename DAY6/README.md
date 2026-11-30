# Day 6 – Workflows, planning and LangGraph
## Overview

On Day 6 of the Agentic AI workshop, I explored how to build AI agents using **LangChain, LangGraph and Groq**. The main focus was on intent-based routing and tool calling.

I learned how an LLM can understand a user's request, decide what action needs to be performed, and use external tools to provide answers instead of depending only on its own knowledge.

## 1. Intent-Based Routing – PrintSmart

In the first task, I worked on an intent-based routing system for my printing business, PrintSmart.

The main idea was to identify the intention behind a customer's message and route it to the appropriate agent.

I divided customer messages into three categories:

- **Order:** When a customer wants to place a printing order.
- **FAQ:** When a customer asks about printing prices, services or policies.
- **Other:** For greetings and messages unrelated to the printing business.

### How it works

1. The customer sends a message.
2. An LLM-based classifier identifies the intent.
3. Pydantic structured output is used to get the classification in a defined format.
4. LangGraph uses conditional routing to direct the request.
5. Based on the intent, the FAQ agent, Order agent or Other handler processes the message.

### Concepts I learned

- `TypedDict` – To define the structure of the graph state.
- `Pydantic` – To get structured output from the LLM.
- `with_structured_output()` – To make the model return output in a predefined format.
- `StateGraph` – To create the workflow.
- `add_node()` – To add different processing functions to the graph.
- `add_conditional_edges()` – To route requests based on the detected intent.
- `create_agent()` – To create agents with specific instructions and tools.

I also created separate system prompts for the FAQ and Order agents so that each agent could handle its own responsibilities.

## 2. Tool Calling Using LangGraph and LangChain

In the second task, I explored how an AI agent can interact with external tools.

Instead of answering every question directly, the LLM can decide whether it needs a tool to complete the user's request.

I worked with two external tools:

- **Wikipedia:** To retrieve information about different topics.
- **Arxiv:** To search for research papers and academic information.

I created these tools using `WikipediaQueryRun` and `ArxivQueryRun` from LangChain Community.

### Building the chatbot

I created a chatbot workflow using LangGraph.

The workflow contains two main nodes:

- **Chatbot Node:** The LLM processes the user's message and decides whether a tool is required.
- **Tools Node:** Executes the tool requested by the LLM.

### How the workflow works

1. The user sends a message to the chatbot.
2. The LLM processes the message.
3. If external information is required, the LLM generates a tool call.
4. `tools_condition` checks whether the model has requested a tool.
5. `ToolNode` executes the requested tool.
6. The tool result is passed back to the chatbot.
7. The LLM uses the tool result to generate the final response.

### Concepts I learned

- `bind_tools()` – To make tools available to the LLM.
- `ToolNode` – To execute the tools requested by the model.
- `tools_condition` – To decide whether the workflow should execute a tool or end.
- `add_messages` – To manage and update messages in the graph state.
- `Annotated` – To associate additional behavior with state fields.
- `graph.stream()` – To observe the execution of the graph step by step.

## Key Takeaways

By completing these tasks, I understood that:

- An LLM can classify user requests and route them to different agents.
- LangGraph helps control the flow of an agentic application.
- Tools allow an LLM to interact with external information sources.
- Tool calling involves a cycle between the chatbot and the tools.
- Different agents can be assigned different responsibilities using separate prompts and tools.

## Technologies Used

- Python
- LangChain
- LangGraph
- Groq
- Pydantic
- Wikipedia API
- Arxiv API
- Google Colab
