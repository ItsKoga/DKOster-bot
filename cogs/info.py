import discord
from discord.ext import commands, tasks
from discord.commands import slash_command, Option

import time as tm
import asyncio

import os

import log_helper
import settings
import system

def format_percent(chance):
    return f"{round(chance * 100, 1):g}%"


def format_duration(seconds):
    if seconds % 86400 == 0:
        days = seconds // 86400
        return "einem Tag" if days == 1 else f"{days} Tagen"
    if seconds % 3600 == 0:
        hours = seconds // 3600
        return "einer Stunde" if hours == 1 else f"{hours} Stunden"
    minutes = seconds // 60
    return "einer Minute" if minutes == 1 else f"{minutes} Minuten"


log = log_helper.create("Info")


class Info(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @slash_command(name="info", description="Zeigt die Erklärung des Bots an", guild_only=True)
    async def info(self, ctx):
        log(f"{ctx.author.name} hat /info ausgeführt!", "USER_ACTION")
        class View(discord.ui.View):
            def __init__(self):
                super().__init__()
                self.value = ctx.author.id
                self.timeout = 60

            @discord.ui.button(emoji="<:info:1032012910702104687>", style=discord.ButtonStyle.gray)
            async def info(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title="<:info:1032012910702104687> Osterevent", 
                                      description="Sammle während des Events so viele Punkte wie möglich, suche <:Eier_Nest:1221556705490636880>, wirf andere mit :egg: ab, kämpfe gegen sie im Eierditschen und lasse :cake: von deiner Oma backen, um die Punkte zu sichern!", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="<:Schoko_Ei:1221556659030196284>", style=discord.ButtonStyle.gray)
            async def schoko(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title="<:Schoko_Ei:1221556659030196284> Schokoladenei", 
                                      description="<:Schoko_Ei:1221556659030196284> finden sich in <:Eier_Nest:1221556705490636880> und lassen sich zu :cake: verarbeiten, sodass diese nicht mehr gestohlen werden können. <:Schoko_Ei:1221556659030196284> ist 1 Punkt wert.", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="🥚", style=discord.ButtonStyle.gray)
            async def osterei(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title=":egg: Rohes Ei", 
                                      description=f"Rohe Eier finden sich in <:Eier_Nest:1221556705490636880>, mit ihnen können andere Spieler abgeworfen werden, um <:Schoko_Ei:1221556659030196284> von diesen zu klauen. Außerdem werden sie benötigt, um einen :cake: zu backen. Es ist jedoch zu beachten, dass sie nach {format_duration(settings.UNCOOKED_ROT_SECONDS)} verfaulen.", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="<:osterei:962802014226640996>", style=discord.ButtonStyle.gray)
            async def gekocht(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title="<:osterei:962802014226640996> Gekochtes Ei", 
                                      description=f"Mit <:osterei:962802014226640996> lässt sich mit /fight Eierditschen spielen, sowie mit /group_fight ein Gruppenkampf starten. Gespielt wird um <:Schoko_Ei:1221556659030196284>, beim Eierditschen können {settings.FIGHT_MIN_BET}-{settings.FIGHT_MAX_BET} und beim Gruppenkampf {settings.GROUP_FIGHT_MIN_BET}-{settings.GROUP_FIGHT_MAX_BET} gesetzt werden. Bei einem normalen Eierditschen erhält der Gewinner alle <:Schoko_Ei:1221556659030196284>, bei einem Gruppenkampf der erste Platz {format_percent(settings.GROUP_FIGHT_REWARD_SPLIT[0])} des Gesamteinsatzes, Platz 2 {format_percent(settings.GROUP_FIGHT_REWARD_SPLIT[1])} und Platz 3 {format_percent(settings.GROUP_FIGHT_REWARD_SPLIT[2])}, alle anderen teilen sich {format_percent(settings.GROUP_FIGHT_CONSOLATION_SHARE)} als Trostpreis. Wichtig zu beachten ist, dass die <:osterei:962802014226640996> nach {format_duration(settings.COOKED_ROT_SECONDS)} verfaulen.", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="🍰", style=discord.ButtonStyle.gray)
            async def kuchen(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title=":cake: Kuchen", 
                                      description=f"Aus {settings.CAKE_CHOCOLATE_COST}x <:Schoko_Ei:1221556659030196284> und {settings.CAKE_UNCOOKED_COST}x :egg: lässt sich von deiner Oma ein :cake: backen, welcher {settings.CAKE_POINTS} Punkte wert ist. Deine Oma beschützt diesen Kuchen, sodass er nicht geklaut werden kann. Alternativ kann man mit einer {format_percent(settings.CAKE_DROP_CHANCE)} Chance aus einem Special Nest auch einen bekommen.", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="⭐", style=discord.ButtonStyle.gray)
            async def special(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title=":star: Special Items", 
                                      description="- **Eiertalisman:** Dieser erhöht die Chance auf <:osterei:962802014226640996> oder :egg:, mit /talisman kann eingestellt werden welche Chance erhöht werden soll. Dafür sinkt die Chance auf die jeweils andere Eiersorte.\n\
- **Hasenpfote:** Eine Hasenpfote verdoppelt deine nächste Suche, du erhältst doppelt so viele Eier, Hasenpfoten und Kuchen. Hasenpfoten werden nur benutzt, wenn du sie mit /hasepfote aktiviert hast, so kannst du sie z.B. bis zum Ende des Events sparen.", color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(emoji="🎫", style=discord.ButtonStyle.gray)
            async def tickets(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title=":ticket: Tickets", 
                                      description="Mit 🎫 nimmst du an einer Special Verlosung am Ende des Events teil, bei der du auch noch einmal Preise abstauben kannst. Ein 🎫 ist ein Eintrag in das Giveaway. 🎫 erhältst du durch /tickets.",
                                        color=0xec6726)
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            @discord.ui.button(label="Commands", style=discord.ButtonStyle.gray)
            async def commands(self, button: discord.ui.Button, interaction: discord.Interaction):
                if interaction.user.id != self.value:
                    return await interaction.response.send_message("Nutze doch /info um dir die Erklärung des Bots anzusehen!", ephemeral=True)
                embed = discord.Embed(title="Commands", 
                                      description=f"- **/collect:** Suche Ostereier im Garten\n\
- **/stats:** Zeigt die Stats eines Users an\n\
- **/leaderboard:** Zeigt die Top {settings.LEADERBOARD_SIZE} der User an\n\
- **/achievements:** Zeigt deine Achievements und Fortschritte\n\
- **/fight:** Startet Eierditschen gegen einen User\n\
- **/group_fight:** Startet ein Gruppeneierditschen (mind. {settings.GROUP_FIGHT_MIN_PLAYERS} Spieler, immer nur einer gleichzeitig)\n\
- **/throw:** Wirf ein :egg: auf einen anderen User, um diesem <:Schoko_Ei:1221556659030196284> zu klauen\n\
- **/bake:** Lässt deine Oma einen :cake: backen\n\
- **/talisman:** Wähle aus ob du mehr <:osterei:962802014226640996> oder :egg: finden möchtest\n\
- **/hasepfote:** Schaltet das automatische Benutzen deiner Hasenpfoten bei /collect an oder aus\n\
- **/notify:** Ändert die Benachrichtigungseinstellungen\n\
- **/tickets:** Tausche <:osterei:962802014226640996> für :ticket:", color=0xec6726)  
                embed.set_footer(text=f"Made by ItsKoga ❤")
                self.enable_all_items()
                button.disabled = True
                await interaction.response.edit_message(embed=embed, view=self)

            async def on_timeout(self):
                self.disable_all_items()
                await self.message.edit(view=self)

        view = View()
        log("/info : View erstellt")
        view.children[0].disabled = True

        embed = discord.Embed(title="<:info:1032012910702104687> Osterevent", 
                              description="Sammle während des Events so viele Punkte wie möglich, suche Osternester, wirf andere mit Eiern ab, kämpfe gegen sie im Eierditschen und lasse Kuchen von deiner Oma backen, um die Punkte zu sichern!", color=0xec6726)
        embed.set_footer(text=f"Made by ItsKoga ❤")
        log("/info : Embed erstellt")
        
        await ctx.response.send_message(embed=embed, view=view, ephemeral=True)
        log("/info : Nachricht gesendet")

            


def setup(bot):
    bot.add_cog(Info(bot))