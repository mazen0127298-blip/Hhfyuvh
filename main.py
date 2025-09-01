import discord
from discord.ext import commands
from discord import app_commands
import os
import json
from typing import List

# ---------- إعدادات ----------
TOKEN = "MTM5NDA5MDg2MzI2ODcyODkxMw.GlvQeI.2WZmOxrfbg-QzGsC-yF0NYjqDCs0zEPS58gnMg"
GUILD_ID = None  # تقدر تسيبها None

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------- إنشاء ملفات تلقائية ----------
if not os.path.exists("data.json"):
    with open("data.json", "w", encoding="utf-8") as f:
        json.dump({}, f, ensure_ascii=False, indent=4)

# ---------- كلاس القائمة المنسدلة ----------
class RoleSelect(discord.ui.Select):
    def __init__(self, roles):
        options = [
            discord.SelectOption(label=role.name, value=str(role.id))
            for role in roles
        ]
        super().__init__(
            placeholder="اختر لونك المفضل 🎭",
            options=options,
            min_values=1,
            max_values=len(options)  # يقدر يختار أكتر من رول
        )

    async def callback(self, interaction: discord.Interaction):
        added_roles = []
        failed_roles = []

        for role_id in self.values:
            role = interaction.guild.get_role(int(role_id))
            if role:
                try:
                    await interaction.user.add_roles(role)
                    added_roles.append(role.mention)
                except Exception:
                    failed_roles.append(role.mention)

        msg = ""
        if added_roles:
            msg += f"✅ تم إعطاؤك: {', '.join(added_roles)}\n"
        if failed_roles:
            msg += f"❌ فشل مع: {', '.join(failed_roles)}"

        await interaction.response.send_message(msg, ephemeral=True)

class RoleView(discord.ui.View):
    def __init__(self, roles):
        super().__init__(timeout=None)
        self.add_item(RoleSelect(roles))

# ---------- Events ----------
@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync(guild=discord.Object(id=GUILD_ID)) if GUILD_ID else await bot.tree.sync()
        print(f"✅ تم تشغيل البوت {bot.user}")
        print(f"✅ عدد أوامر سلاش متزامنة: {len(synced)}")
    except Exception as e:
        print(f"❌ خطأ أثناء المزامنة: {e}")

# ---------- أوتوكومبليت للرولات ----------
async def role_autocomplete(interaction: discord.Interaction, current: str):
    roles = [
        app_commands.Choice(name=role.name, value=str(role.id))
        for role in interaction.guild.roles
        if current.lower() in role.name.lower()
        and role != interaction.guild.default_role
        and role < interaction.guild.me.top_role
    ]
    return roles[:25]  # ديسكورد يسمح بـ 25 اختيار بس

# ---------- أمر سلاش ----------
@bot.tree.command(name="test", description="اعمل رسالة واختار رولات")
@app_commands.describe(
    message="اكتب الرسالة اللي هتظهر في الإيمبد",
    role1="اختار رول أول",
    role2="اختار رول تاني (اختياري)",
    role3="اختار رول ثالث (اختياري)"
)
@app_commands.autocomplete(role1=role_autocomplete, role2=role_autocomplete, role3=role_autocomplete)
async def test(interaction: discord.Interaction, message: str, role1: str, role2: str = None, role3: str = None):
    guild = interaction.guild

    role_ids = [r for r in [role1, role2, role3] if r]
    roles = [guild.get_role(int(r)) for r in role_ids]

    if not roles:
        await interaction.response.send_message("❌ مفيش رولات متاحة.", ephemeral=True)
        return

    embed = discord.Embed(
        title="اختر لونك المفضل 🎭",
        description=message,
        color=discord.Color.random()
    )
    embed.set_footer(text=f"طلب بواسطة: {interaction.user.display_name}")

    await interaction.response.send_message(embed=embed, view=RoleView(roles))

# ---------- Run ----------
bot.run(TOKEN)