# External Tool Definitions

Each JSON file in this directory describes an external tool integration.

## Platform Mapping

| Platform | How to use .tools/ |
|---|---|
| **Claude Code** | Convert to `.mcp.json` format (mcpServers object). Each file → one server entry. |
| **OpenAI / GPT-4o** | Use as reference for Function Calling schema. Each `actions[]` entry → one function. |
| **LangChain** | Instantiate a `Tool` or `BaseTool` subclass per spec. |
| **CrewAI** | Pass as `tools=[]` argument when creating `Agent` instances. |
| **Custom loops** | Implement each spec as an API call wrapper in your tool executor. |

## Required Environment Variables
All tools require their env vars to be present at runtime. Add them to `.env.local`.
See `.env.example` for the complete list.
