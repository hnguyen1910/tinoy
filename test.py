import nextcord,random

class React(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.value = None

    @nextcord.ui.button(label='Đánh', style=nextcord.ButtonStyle.primary)
    async def confirm1(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.value = True
        counter = random.randint(1, 100)
        if counter >= 75:
            counter_dam = random.randint(4,21) + random.randint(4,21)
            await interaction.response.send_message(f"Successfully countered your opponent! Gave {counter_dam} damage.")
        elif counter < 75:
            attack_dam = random.randint(4,21)
            await interaction.response.send_message(f"Failed to counter your opponent. You received {attack_dam} damage.")

    @nextcord.ui.button(label='Dodge', style=nextcord.ButtonStyle.primary)
    async def confirm2(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.value = True
        dodge = random.randint(1, 100)
        if dodge >= 50:
            await interaction.response.send_message(f"Successfully dodged the attack.")
        else:
            attack_dam = random.randint(4,21)
            await interaction.response.send_message(f"Failed to dodge the attack. You received {attack_dam} damage.")

    @nextcord.ui.button(label='Defend', style=nextcord.ButtonStyle.primary)
    async def confirm3(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.value = True
        defend = random.randint(4,21)
        attack_dam = random.randint(4,21)
        if attack_dam <= defend:
            await interaction.response.send_message(f"Blocked all damage. Not a scratch!")
        else:
            total_dam = attack_dam - defend
            await interaction.response.send_message(f"Defended {defend} damage out of {attack_dam} damage. You received {total_dam} damage.")

class Act(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=180)
        self.value = None

    @nextcord.ui.button(label='Attack', style=nextcord.ButtonStyle.primary)
    async def action1(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.value = True
        await interaction.response.send_message(f"{interaction.user.display_name} attacks.")
        view = React()
        channel = interaction.channel
        await channel.send("How will you respond to the attack?", view = view)
        await view.wait()
        
    @nextcord.ui.button(label='Heal', style=nextcord.ButtonStyle.primary)
    async def action2(self, button: nextcord.ui.Button, interaction: nextcord.Interaction):
        self.value = True
        heal = random.randint(1,21)
        await interaction.response.send_message(f'You healed {heal} hp.')
