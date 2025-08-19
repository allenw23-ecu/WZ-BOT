import discord
import wz_funcs
import faction
import asset

DISCORD_TOKEN = "MTQwNzE3NjU0NjI4MzY4ODEwMQ.GlXPc-.y78fFHP8HJiV3mA4_DtC7wXubwMZD7pnNgU2ro"

# initialise content lists
faction.load_factions()
asset.load_assets()

client = discord.Client(intents=discord.Intents.all())

@client.event
async def on_ready():
    print('We have logged in as {0.user}'.format(client))

#@client.event
#async def on_member_join(member):
#    await member.create_dm()
#    await member.dm_channel.send(
#        f'Hi {member.name}, welcome to the Warzone Project Discord server! \n'
#    )

@client.event
async def on_message(message):

    # prevent bot from replying to self
    print(message.author, message.content)
    if message.author == client.user:
        return

    #bot messages functionality
    if message.content.startswith('!wz'):

        # Greeting functionality for testing
        if message.content == '!wz hello' or message.content == '!wz Hello':
            await message.channel.send('Hello')

        # wz match record code
        if message.content == '!wz record' or message.content == '!wz Record':
            record = wz_funcs.record()
            await message.channel.send(record)

        #wz bot content lists interaction functionality
        if message.content == '!wz addAsset':
            assetMsg = wz_funcs.addAsset()
            await message.channel.send(assetMsg)
        if message.content == '!wz addFaction':
            factionMsg = wz_funcs.addFaction()
            await message.channel.send(factionMsg)
        if message.content == '!wz addRP':
            rpmsg = wz_funcs.addRP()
            await message.channel.send(rpmsg)
        if message.content == '!wz rmvRP':
            rpmsg = wz_funcs.rmvRP()
            await message.channel.send(rpmsg)
        if message.content == '!wz setRP':
            rpmsg = wz_funcs.setRP()
            await message.channel.send(rpmsg)


    #ignore all other messages
    else:
        return

client.run(DISCORD_TOKEN)





