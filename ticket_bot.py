import os
import discord
from discord.ext import commands

BOT_TOKEN = os.getenv("TOKEN")  # לא לשים טוקן בקובץ!

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

TICKET_CATEGORY_NAME = "Tickets"


# ---------- פאנל פתיחת טיקטים ----------
class TicketPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="בחינה לשוטר", style=discord.ButtonStyle.green, emoji="👮", custom_id="ticket_exam")
    async def police_exam(self, interaction, button):
        await create_ticket(interaction, "בחינה-לשוטר")

    @discord.ui.button(label="שאלה", style=discord.ButtonStyle.blurple, emoji="❓", custom_id="ticket_question")
    async def question(self, interaction, button):
        await create_ticket(interaction, "שאלה")

    @discord.ui.button(label="תלונה על שוטר", style=discord.ButtonStyle.red, emoji="🚨", custom_id="ticket_police_complaint")
    async def complain_police(self, interaction, button):
        await create_ticket(interaction, "תלונה-על-שוטר")


# ---------- פאנל צוות ----------
class StaffPanel(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Close Ticket", emoji="🔴", style=discord.ButtonStyle.danger, custom_id="close_ticket")
    async def close_ticket(self, interaction, button):
        await interaction.channel.delete()

    @discord.ui.button(label="Add Member", emoji="➕", style=discord.ButtonStyle.success, custom_id="add_member")
    async def add_member(self, interaction, button):
        modal = AddMemberModal()
        await interaction.response.send_modal(modal)

    @discord.ui.button(label="Transcript", emoji="📘", style=discord.ButtonStyle.primary, custom_id="transcript_ticket")
    async def transcript(self, interaction, button):
        await interaction.response.send_message("📘 טרנסקריפט יתווסף בהמשך...", ephemeral=True)

    @discord.ui.button(label="Send Log", emoji="📤", style=discord.ButtonStyle.secondary, custom_id="send_log_ticket")
    async def send_log(self, interaction, button):
        await interaction.response.send_message("📤 לוג יישלח בהמשך...", ephemeral=True)


# ---------- מודל הוספת משתמש ----------
class AddMemberModal(discord.ui.Modal, title="הוספת משתמש לטיקט"):
    username = discord.ui.TextInput(label="שם המשתמש להוספה")

    async def on_submit(self, interaction):
        member = discord.utils.get(interaction.guild.members, name=self.username.value)
        if member:
            await interaction.channel.set_permissions(member, read_messages=True, send_messages=True)
            await interaction.response.send_message(f"המשתמש {member.mention} נוסף!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ משתמש לא נמצא.", ephemeral=True)


# ---------- יצירת טיקט ----------
async def create_ticket(interaction, ticket_type):
    guild = interaction.guild

    category = discord.utils.get(guild.categories, name=TICKET_CATEGORY_NAME)
    if category is None:
        category = await guild.create_category(TICKET_CATEGORY_NAME)

    channel = await guild.create_text_channel(
        name=f"{ticket_type}-{interaction.user.name}",
        category=category,
        overwrites={
            guild.default_role: discord.PermissionOverwrite(read_messages=False),
            interaction.user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
        }
    )

    embed = discord.Embed(
        title=f"טיקט חדש: {ticket_type}",
        description=f"{interaction.user.mention} פתח טיקט בנושא **{ticket_type}**",
        color=0x2f3136
    )

    await channel.send(embed=embed, view=StaffPanel())
    await interaction.response.send_message(f"🎫 טיקט נפתח → {channel.mention}", ephemeral=True)


# ---------- אירוע הפעלה ----------
@bot.event
async def on_ready():
    print(f"✅ הבוט עלה בתור: {bot.user}")
    bot.add_view(TicketPanel())


# ---------- פקודה לשליחת פאנל ----------
@bot.command()
async def panel(ctx):
    embed = discord.Embed(
        title="📩 מערכת טיקטים",
        description="בחר את סוג הטיקט שתרצה לפתוח:",
        color=0x5865F2
    )
    await ctx.send(embed=embed, view=TicketPanel())


bot.run(BOT_TOKEN)
