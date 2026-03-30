# Walkthrough: Building a Single-Node Agent

This guide walks through building a simple conversational agent from scratch using the Agent Builder. By the end you will have a working agent that responds to user messages using an LLM and a system prompt you define.

The example agent is a **Cat Fact Checker** — it receives a claim about cats and tells you whether it is true or false.

---

## Prerequisites

1. PostgreSQL 17+ running locally with the pgvector extension installed.
2. An LLM API key. LiteLLM is the provider, so any model it supports works (OpenAI, Anthropic, etc.). Export the relevant key before starting:

```bash
# For OpenAI
export OPENAI_API_KEY=sk-...

# For Anthropic
export ANTHROPIC_API_KEY=sk-ant-...
```

3. The app running — start it with:

```bash
./run.sh
```

4. Open **http://localhost:5173** in your browser.

---

## Step 1 — Create the Agent

You land on the **Agents** page. This is the home screen — it lists all agents you have built.

1. Click the **New Agent** button in the top-right corner.
2. Fill in the form:
   - **Name:** `Cat Fact Checker`
   - **Description:** `Checks whether cat facts are true or false`
3. Click **Create**.

The agent appears in the table. Click its name to open it. You are taken to the **Graph** tab.

---

## Step 2 — Create a Prompt

Before building the graph, create the system prompt the agent will use. Click **Prompts** in the left sidebar.

You see a split view — versions on the left, editor on the right. No prompts exist yet.

1. Click the **+** button next to "Versions".
2. Fill in the form:
   - **Name:** `cat-checker`
   - **Content:**

```
You are an expert on domestic cats.

When a user presents a claim about cats, assess whether it is true or false.

If it is true, say: "That's true!"
If it is false, say: "That's not true." and briefly explain why.
If you are not sure, say: "I'm not sure about that one."

Keep your responses to one or two sentences.
```

3. Leave **Variables** empty (this prompt has no Jinja2 variables).
4. Click **Create Version**.

The prompt appears in the version list on the left, marked as **v1 (active)**. This is the version the agent will use.

---

## Step 3 — Build the Graph

Click **Graph** in the left sidebar to return to the visual editor.

You see three panels:
- **Node Palette** (left) — draggable node types
- **Canvas** (centre) — the graph workspace
- **Node Config** (right, appears when a node is selected)

For a single-node agent, you need one **Processing** node that handles everything — receiving the user message, calling the LLM, and returning a response.

### Add the processing node

1. Drag the **Processing** node from the palette onto the canvas. Drop it anywhere in the centre. A node labelled "processing node" appears.

### Configure it

1. Click the node to open the config panel on the right.
2. Change the **Name** to `checker`.
3. **Type** should already say "Processing" — leave it.
4. The **Prompt** dropdown appears because this is a processing node. Select **cat-checker (v1)** from the list.
5. Leave **Extra Configuration** empty.
6. Click **Save**.

Your graph now has a single processing node with the cat-checker prompt attached.

> **What about Entry and Exit nodes?**
>
> A full production graph would have separate Entry, Processing, and Exit nodes connected by edges. For a minimal single-node agent, the processing node handles the entire flow. The graph validator will flag this as incomplete (no entry/exit nodes), but the chat interface still works because it invokes the node directly.

---

## Step 4 — Chat With Your Agent

Click **Chat** in the left sidebar. A chat session is created automatically.

You see a message input at the bottom. Try it:

1. Type: `Cats can rotate their ears 180 degrees`
2. Press Enter or click Send.

The agent responds using your prompt and the LLM. You should see something like:

> **Assistant:** That's true! Cats can rotate their ears up to 180 degrees thanks to the 32 muscles controlling each ear.

Try a false claim:

3. Type: `Cats are colour blind`
4. Press Enter.

> **Assistant:** That's not true. Cats can see blues and greens, though their colour vision is less vivid than humans'.

### Reset the conversation

Click the **Reset** button to clear the chat history and start fresh. The agent forgets all previous messages.

---

## What Just Happened?

Here is the end-to-end flow when you send a message:

```
You type a message
    |
    v
POST /api/chat/sessions/{id}/messages
    |
    v
ChatStore looks up your session's GraphAgent
    |
    v
GraphAgent.send(message)
    |
    v
NodeExecutor runs the "checker" node:
  1. Reads prompt_id from node configuration
  2. Calls PromptService.render() to get the system prompt
  3. Builds message list:  [system prompt, ...conversation history]
  4. Calls LiteLLM → your LLM provider
  5. Returns the response
    |
    v
Response displayed in the chat UI
```

The conversation history is maintained in memory for the duration of the session. Each message you send includes the full history, so the agent has context from earlier in the conversation.

---

## Next Steps

This walkthrough covered the simplest possible agent. Here is what you can explore from here:

### Add knowledge retrieval

1. Go to the **Knowledge** tab.
2. Upload a text file, PDF, or markdown document containing cat facts.
3. The system chunks the document, embeds it with sentence-transformers, and stores vectors in pgvector.
4. Back in the **Graph** tab, select your processing node and add the knowledge base ID to the extra configuration: `{"knowledge_base_id": "<uuid>"}`.
5. Now when a user asks a question, the agent retrieves relevant chunks from your document and includes them as context alongside the prompt.

### Build a multi-node graph

Instead of one processing node doing everything, build a pipeline:

1. **Entry node** — receives user input
2. **Processing node** — calls the LLM with your prompt
3. **Exit node** — returns the response

Connect them with edges by dragging from one node's handle to another. Click **Validate** to check the graph structure, then **Compile** to build the LangGraph state machine.

### Use prompt variables

Prompts support Jinja2 variables. For example:

```
You are a {{ role }} who specialises in {{ topic }}.
```

When creating the prompt, add `role` and `topic` as variables. At render time, the template is populated with the provided values.

### Run automated tests

1. Go to the **Tests** tab.
2. Create a test set with test cases — each case has multi-turn conversations with expected outputs.
3. Choose an evaluator (exact match, contains, or semantic similarity).
4. Run the test set and review scores.
5. After making changes, run again and use the **Compare** tab to detect regressions.
