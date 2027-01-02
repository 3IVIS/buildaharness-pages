import { generateText, isStepCount, tool } from 'ai'
import { MockLanguageModelV4 } from 'ai/test' // a stand-in, so this runs without a key; use your own model
import { createApprovals, memoryStore } from '@buildaharness/runtime/approval'
import { createToolApprovals } from '@buildaharness/runtime/ai-sdk'
import { z } from 'zod'

const order = { refunded: 0 } // your database
const inputSchema = z.object({ amount: z.number().positive() })

// 1. Say how the action is checked, shown and applied. Put state that must not change into `basis`.
const approvals = createApprovals({
  store: memoryStore(),
  kinds: {
    refund: {
      parse: (raw) => inputSchema.parse(raw),
      preview: async ({ amount }) => ({
        shown: { summary: `Refund ${amount} (already refunded: ${order.refunded})`, reversible: false },
        basis: { refunded: order.refunded },
      }),
      apply: async ({ amount }) => ({ refunded: (order.refunded += amount) }),
    },
  },
})

// 2. Connect it to the tool. Make one gate for each conversation.
const gate = createToolApprovals(approvals, { refund: 'refund' })
const tools = { refund: tool({ description: 'Refund the order', inputSchema, execute: gate.execute('refund') }) }

const usage = { inputTokens: { total: 1 }, outputTokens: { total: 1 } }
const model = new MockLanguageModelV4({
  doGenerate: async ({ prompt }) =>
    prompt.at(-1).role === 'user'
      ? { content: [{ type: 'tool-call', toolCallId: 'call-1', toolName: 'refund', input: '{"amount":10}' }], finishReason: { unified: 'tool-calls' }, usage, warnings: [] }
      : { content: [{ type: 'text', text: 'Done.' }], finishReason: { unified: 'stop' }, usage, warnings: [] },
})

const messages = [{ role: 'user', content: 'Refund 10' }]
const run = () => generateText({ model, messages, tools, toolApproval: gate.toolApproval, stopWhen: isStepCount(3) })

// 3. Show the person what is held.
const first = await run()
const [call] = await gate.hold(first.content)
console.log('Asked:', call.pending.shown.summary)

order.refunded = 85
console.log('Meanwhile 85 was refunded elsewhere.')

// 4. Send the answer back. `true` is the person's yes.
messages.push(...first.responseMessages, { role: 'tool', content: [await gate.respond(call, true)] })
const second = await run()
const result = second.responseMessages.flatMap((m) => (m.role === 'tool' ? m.content : [])).find((p) => p.type === 'tool-result')
console.log('Answer:', JSON.stringify(result.output.value))
console.log('Refunded:', order.refunded)
