import os
import discord
from discord.ext import commands, tasks
import yfinance as yf

TOKEN = os.getenv("TOKEN")

CHANNEL_ID = 1327565801934553169

ALERT_THRESHOLD = 1.0

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

last_price = None


def get_gme_data():
    stock = yf.Ticker("GME")
    data = stock.history(period="1d", interval="1m")

    current_price = float(data["Close"].iloc[-1])
    open_price = float(data["Open"].iloc[0])

    percent = ((current_price - open_price) / open_price) * 100

    return current_price, percent


@bot.event
async def on_ready():
    print(f"{bot.user} 실행됨")
    stock_alert.start()


@bot.command()
async def 겜스(ctx):
    current_price, percent = get_gme_data()

    emoji = "📈" if percent >= 0 else "📉"

    await ctx.send(
        f"{emoji} GME 현재 상황\n"
        f"현재 가격: ${current_price:.2f}\n"
        f"오늘 변동률: {percent:.2f}%"
    )


@tasks.loop(minutes=1)
async def stock_alert():
    global last_price

    current_price, _ = get_gme_data()

    channel = bot.get_channel(CHANNEL_ID)

    if last_price is not None:

        percent_change = ((current_price - last_price) / last_price) * 100

        if abs(percent_change) >= ALERT_THRESHOLD:

            if percent_change > 0:
                await channel.send(
                    f"📈 GME가 +{percent_change:.2f}% 올랐어요!\n"
                    f"현재 가격: ${current_price:.2f}"
                )

            else:
                await channel.send(
                    f"📉 GME가 {percent_change:.2f}% 떨어졌어요!\n"
                    f"현재 가격: ${current_price:.2f}"
                )

    last_price = current_price


bot.run(TOKEN)
