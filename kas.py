import asyncio
import requests
from bs4 import BeautifulSoup
from aiogram import Bot

# --- بياناتك ---
API_TOKEN = '8629632027:AAG6Ng8XsKbKcayULc46igHbGUOeNy99KA4'
CHANNEL_ID = '@koor_r'

LEAGUES_IDS = {
    "🏆 دوري أبطال أوروبا": 25101,
    "🇮🇶 دوري نجوم العراق": 25232,
    "🇸🇦 دوري روشن السعودي": 25184,
    "🇪🇸 الدوري الإسباني": 25110,
    "🏴󠁧󠁢󠁥󠁮󠁧󠁿 الدوري الإنجليزي": 25113,
    "🇮🇹 الدوري الإيطالي": 25114,
    "🇩🇪 الدوري الألماني": 25112,
    "🇫🇷 الدوري الفرنسي": 25111
}

bot = Bot(token=API_TOKEN)

def get_all_football_news():
    try:
        url = "https://www.yallakora.com/match-center/أخبار"
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(r.content, 'html.parser')
        news_list = []
        articles = soup.find_all('div', class_='desc') or soup.find_all('div', class_='cnts')
        for art in articles[:5]:
            h2_tag = art.find('h2')
            a_tag = art.find('a')
            if h2_tag and a_tag:
                title = h2_tag.text.strip()
                link = "https://www.yallakora.com" + a_tag['href']
                img_tag = art.find_previous('img') or art.find('img')
                img = img_tag.get('data-src') or img_tag.get('src') if img_tag else "https://via.placeholder.com/500"
                news_list.append((title, link, img))
        return news_list
    except: return []

def get_league_scores(league_name, league_id):
    try:
        url = f"https://www.kooora.com/?c={league_id}"
        r = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=10)
        r.encoding = 'utf-8'
        soup = BeautifulSoup(r.content, 'html.parser')
        rows = soup.find_all('tr', class_='match_row')
        if not rows: return None
        text = f"📊 {league_name}:\n"
        for row in rows[:5]:
            t1 = row.find('td', class_='team_A')
            t2 = row.find('td', class_='team_B')
            sc = row.find('td', class_='score')
            if t1 and t2 and sc:
                text += f"⚽ {t1.text.strip()} {sc.text.strip()} {t2.text.strip()}\n"
        return text
    except: return None

async def start_broadcasting():
    sent_news = set()
    last_results = ""
    print("🚀 البوت انطلق...")
    await bot.send_message(CHANNEL_ID, "✅ اختبار: البوت متصل بالقناة حالياً!")
    while True:
        try:
            # الأخبار
            news = get_all_football_news()
            for title, link, img in reversed(news):
                if title not in sent_news:
                    caption = f"📢 خبر جديد\n\n📝 {title}\n\n🔗 [التفاصيل]({link})"
                    await bot.send_photo(CHANNEL_ID, photo=img, caption=caption, parse_mode="Markdown")
                    sent_news.add(title)
            
            # النتائج
            current_res = ""
            for name, l_id in LEAGUES_IDS.items():
                res = get_league_scores(name, l_id)
                if res: current_res += res + "—\n"
            
            if current_res and current_res != last_results:
                await bot.send_message(CHANNEL_ID, f"🏁 تحديث النتائج\n\n{current_res}", parse_mode="Markdown")
                last_results = current_res
            
            await asyncio.sleep(600) # فحص كل 10 دقائق
        except: await asyncio.sleep(60)

if __name__ == '__main__':
    asyncio.run(start_broadcasting())