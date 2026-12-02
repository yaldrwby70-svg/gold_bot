import requests
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

TOKEN = "8810671980:AAGcFdtXXEVFtK0ReVwCql3ZeioNZlzAbYY"

def get_ohlc():
    url = "https://api.coingecko.com/api/v3/coins/pax-gold/ohlc?vs_currency=usd&days=2"
    r = requests.get(url, timeout=20).json()
    return r

def rsi(closes):
    gains=[]; losses=[]
    for i in range(1, len(closes)):
        d=closes[i]-closes[i-1]
        gains.append(max(d,0)); losses.append(max(-d,0))
    ag=sum(gains[-14:])/14; al=sum(losses[-14:])/14
    if al==0: return 100
    rs=ag/al; return 100-(100/(1+rs))

def ma(data,p): return sum(data[-p:])/p

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("بوت الذهب جاهز\nاكتب /gold")

async def gold(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        candles=get_ohlc(); closes=[c[4] for c in candles]; price=closes[-1]
        r=rsi(closes); m20=ma(closes,20)
        sup=min([c[3] for c in candles]); res=max([c[2] for c in candles])
        rec="شراء من الدعم" if price<=sup+5 and r<40 else "بيع من المقاومة" if price>=res-5 and r>60 else "انتظار - السعر في النص"
        msg=f"توصية الذهب XAU/USD\nالسعر: {round(price,2)}\nRSI: {round(r,1)}\n----------------\nمقاومة: {round(res,2)}\nدعم: {round(sup,2)}\n----------------\nالتوصية: {rec}\nالدخول: {round(price,2)}\nالستوب: {round(sup,2)}\nالهدف: {round(res,2)}"
        await update.message.reply_text(msg)
    except Exception as e:
        await update.message.reply_text("مشكلة: "+str(e))

app=ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start",start))
app.add_handler(CommandHandler("gold",gold))
print("شغال...")
app.run_polling()
