import discord
from discord.ext import commands
from discord import app_commands
import json
import os

# ----------------------
# JSON 관리
# ----------------------
def load_data():
    if not os.path.exists("reservation.json"):
        with open("reservation.json", "w", encoding="utf-8") as f:
            f.write("[]")
    with open("reservation.json", "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open("reservation.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# ----------------------
# 설정 로드
# ----------------------
with open("config.json", "r", encoding="utf-8") as f:
    config = json.load(f)

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ----------------------
# 역할 자동 생성
# ----------------------
async def get_or_create_role(guild: discord.Guild):
    role_name = config["reservation_role_name"]
    role = discord.utils.get(guild.roles, name=role_name)

    if role:
        return role

    # 역할 없으면 새로 만들기
    return await guild.create_role(
        name=role_name,
        color=discord.Color.from_str("#ffb6c1"),  # 핑크
        reason="Teddy Server 사전예약 자동생성 역할"
    )


# ----------------------
# 버튼 뷰
# ----------------------
class TeddyReserveButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="🧸 사전예약 참여하기 💗", style=discord.ButtonStyle.red)
    async def reserve(self, interaction: discord.Interaction, button: discord.ui.Button):
        user_id = str(interaction.user.id)
        data = load_data()

        # 중복 체크
        if user_id in data:
            return await interaction.response.send_message(
                f"💗 이미 예약 완료 상태예요, {interaction.user.mention}! 🧸",
                ephemeral=True
            )

        # 데이터 추가
        data.append(user_id)
        save_data(data)

        # 역할 지급
        role = await get_or_create_role(interaction.guild)
        await interaction.user.add_roles(role)

        # DM 안내
        try:
            await interaction.user.send(
                f"""
🧸✨ **Teddy Server 사전예약 완료!** ✨💗  

{interaction.user.mention} 님,  
귀여운 테디월드로 들어올 준비가 끝났어요!  
앞으로의 안내는 서버 공지에서 확인해 주세요 🎀  
"""
            )
        except:
            pass

        await interaction.response.send_message(
            f"🎀 **사전예약 완료!** {interaction.user.mention} 귀여운 테디 월드에서 기다릴게요 💗",
            ephemeral=True
        )


# ----------------------
# /사전예약
# ----------------------
@bot.tree.command(name="사전예약", description="Teddy Server 사전예약 UI를 출력합니다.")
async def reserve_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🧸✨ Teddy Server 사전예약 오픈! ✨💗",
        description=(
            "🎀 **테디 월드로 여행 떠나볼래요?**\n"
            "아래 버튼을 눌러 사전예약을 진행해 주세요!\n\n"
            "💗 사전예약자에게는 특별한 **Teddy Pre-Access 역할**이 지급돼요!\n"
        ),
        color=0xffb6c1
    )

    embed.set_footer(text="Teddy Server · 귀여움은 언제나 옳다 🧸✨")

    await interaction.response.send_message(
        embed=embed,
        view=TeddyReserveButton()
    )


# ----------------------
# /예약자 → 예약자 리스트 조회
# ----------------------
@bot.tree.command(name="예약자", description="사전예약한 유저 리스트를 보여줍니다.")
async def show_reservation_list(interaction: discord.Interaction):
    data = load_data()

    if not data:
        return await interaction.response.send_message("아직 사전예약한 유저가 없어요 🧸", ephemeral=True)

    names = []
    for user_id in data:
        user = interaction.guild.get_member(int(user_id))
        names.append(user.mention if user else f"<@{user_id}>")

    embed = discord.Embed(
        title="🧸 Teddy Server 사전예약자 목록",
        description="\n".join(names),
        color=0xffc0cb
    )

    await interaction.response.send_message(embed=embed)


# ----------------------
# /예약취소 → 예약 취소 + 역할 제거
# ----------------------
@bot.tree.command(name="예약취소", description="본인의 사전예약을 취소합니다.")
async def cancel_reservation(interaction: discord.Interaction):
    user_id = str(interaction.user.id)
    data = load_data()

    if user_id not in data:
        return await interaction.response.send_message(
            "❗ 사전예약 정보가 없어요! 먼저 사전예약을 해주세요 🧸",
            ephemeral=True
        )

    # JSON에서 제거
    data.remove(user_id)
    save_data(data)

    # 역할 제거
    role = discord.utils.get(interaction.guild.roles, name=config["reservation_role_name"])
    if role:
        await interaction.user.remove_roles(role)

    await interaction.response.send_message(
        "🧸💗 사전예약이 취소되었어요. 다시 돌아올 때까지 기다릴게요!",
        ephemeral=True
    )


# ----------------------
# Ready
# ----------------------
@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"🧸 Teddy Bot 실행됨: {bot.user}")


# ----------------------
# Run
# ----------------------
bot.run(config["token"])
