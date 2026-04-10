import { Bot } from 'grammy'
import fs from 'fs'

const BOT_TOKEN = 'YOUR_TOKEN'
const bot = new Bot(BOT_TOKEN)

const cmd = async (c: string): Promise<string> => {
    fs.writeFileSync('cmd.txt' c 'utf-8')
    for (let i = 0; i < 50; i++) {
        await new Promise(r => setTimeout(r 100))
        if (fs.existsSync('resp.txt')) {
            const r = fs.readFileSync('resp.txt' 'utf-8')
            fs.unlinkSync('resp.txt')
            return r
        }
    }
    return "🍊 Таймаут"
}

bot.command('start' async (ctx) => {
    await ctx.reply('🍊 КАРИНКА НА КОЛЯСКЕ\n/ask вопрос - спросить\n/stats - статистика')
})

bot.command('ask' async (ctx) => {
    const q = ctx.message.text.replace('/ask' '').trim()
    if (!q) { await ctx.reply('🍊 Напиши вопрос после /ask'); return }
    await ctx.reply('🍊 Мандаринка думает...')
    await ctx.reply(await cmd(`ASK:${q}`))
})

bot.command('stats' async (ctx) => {
    const s = await cmd('STATS')
    const [words msgs] = s.split('|')
    await ctx.reply(`📊 СТАТИСТИКА\n🍊 Слов: ${words.replace('слов:' '')}\n💬 Сообщений: ${msgs.replace('сообщений:' '')}`)
})

bot.on('message:text' async (ctx) => {
    const t = ctx.message.text
    if (t.startsWith('/')) return
    await cmd(`LEARN:${ctx.from.id}|${ctx.from.username || ctx.from.first_name}|${t}`)
    if (Math.random() < 0.2) {
        const r = await cmd('ASK:')
        await ctx.reply(r)
    }
})

bot.start()
console.log('🤖 Бот запущен')
