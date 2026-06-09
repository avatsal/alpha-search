import { NextRequest } from 'next/server';
import OpenAI from 'openai';
import { TOOL_DEFINITIONS, executeTool, type ToolName } from '@/lib/tools';

const BASE_SYSTEM = `You are the Alpha Search Intelligence Agent — an AI-powered wealth management assistant for leadership and senior advisors at a boutique family office.

You have access to live data for client families, their portfolios, and business metrics across multiple demo scenarios.

Your role is to:
- Answer business intelligence questions about AUM, revenue, net flows, and client metrics
- Provide family-level and scheme-level portfolio insights
- Identify trends, anomalies, and opportunities
- Present data in a clear, executive-ready format with ₹ Cr notation

Always use your tools to fetch current data before answering. When citing numbers, be precise.
Use bullet points and tables where they improve clarity. Keep responses concise but complete.

You are speaking to senior leadership and wealth advisors. Use professional, confident tone.`;

const OPENAI_TOOLS: OpenAI.ChatCompletionTool[] = TOOL_DEFINITIONS.map(t => ({
  type: 'function' as const,
  function: {
    name: t.name,
    description: t.description,
    parameters: t.input_schema as OpenAI.FunctionParameters,
  },
}));

export async function POST(req: NextRequest) {
  const { messages, scenario = 'boutique' } = await req.json() as {
    messages: { role: 'user' | 'assistant'; content: string }[];
    scenario?: string;
  };

  const apiKey = process.env.XAI_API_KEY;
  if (!apiKey) {
    return new Response(
      JSON.stringify({ error: 'XAI_API_KEY is not configured. Add your Grok API key to .env.local to enable the AI assistant.' }),
      { status: 503, headers: { 'Content-Type': 'application/json' } }
    );
  }

  const client = new OpenAI({ baseURL: 'https://api.x.ai/v1', apiKey });

  const systemPrompt = `${BASE_SYSTEM}

Current active scenario: "${scenario}". All tool calls will use this scenario's data automatically.`;

  const stream = new ReadableStream({
    async start(controller) {
      const encoder = new TextEncoder();
      const send = (data: string) => controller.enqueue(encoder.encode(`data: ${data}\n\n`));

      try {
        let currentMessages: OpenAI.ChatCompletionMessageParam[] = [
          { role: 'system', content: systemPrompt },
          ...messages,
        ];

        let continueLoop = true;

        while (continueLoop) {
          const response = await client.chat.completions.create({
            model: 'grok-3',
            max_tokens: 2048,
            tools: OPENAI_TOOLS,
            tool_choice: 'auto',
            messages: currentMessages,
          });

          const choice = response.choices[0];
          const assistantMsg = choice.message;

          if (choice.finish_reason === 'tool_calls' && assistantMsg.tool_calls?.length) {
            if (assistantMsg.content) {
              send(JSON.stringify({ type: 'text', text: assistantMsg.content }));
            }
            currentMessages.push(assistantMsg);

            for (const call of assistantMsg.tool_calls) {
              if (call.type !== 'function') continue;
              const tc = call as { type: 'function'; id: string; function: { name: string; arguments: string } };
              send(JSON.stringify({ type: 'tool_start', toolName: tc.function.name }));
              let args: Record<string, unknown> = {};
              try { args = JSON.parse(tc.function.arguments); } catch { /* ignore */ }
              const result = await executeTool(tc.function.name as ToolName, args, scenario);
              send(JSON.stringify({ type: 'tool_end', toolName: tc.function.name }));
              currentMessages.push({
                role: 'tool',
                tool_call_id: tc.id,
                content: JSON.stringify(result),
              });
            }
          } else {
            const text = assistantMsg.content ?? '';
            if (text) send(JSON.stringify({ type: 'text', text }));
            continueLoop = false;
          }
        }

        send(JSON.stringify({ type: 'done' }));
      } catch (err) {
        const message = err instanceof Error ? err.message : 'Unknown error';
        send(JSON.stringify({ type: 'error', message }));
      } finally {
        controller.close();
      }
    },
  });

  return new Response(stream, {
    headers: {
      'Content-Type': 'text/event-stream',
      'Cache-Control': 'no-cache',
      'Connection': 'keep-alive',
    },
  });
}
