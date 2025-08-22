import discord
import wz_funcs
import faction
import asset
from wz_funcs import matchExport, msgDecoder, fail_log_init

DISCORD_TOKEN = "MTQwNzE3NjU0NjI4MzY4ODEwMQ.GlXPc-.y78fFHP8HJiV3mA4_DtC7wXubwMZD7pnNgU2ro"
RECORD_CHANNEL_ID = 799556369929207828
LOGFILE = fail_log_init()
# initialise content lists
wz_funcs.loadContentLists()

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
        if message.content == '!wz rec':
            channel = client.get_channel(RECORD_CHANNEL_ID)
            if channel is None:
                print("Channel not found. Check your ID or bot's permissions.")
                await client.close()
                return

            print(f"Reading messages from: #{channel.name}")
            await message.channel.send("Reading messages from: #" + channel.name + "\n")
            # Fetch all messages (as many as allowed)
            # add exception logic from recTest HERE ***
            async for message in channel.history(limit=None, oldest_first=True):
                wz_funcs.recorder(message,LOGFILE)

        #wz match single record test
        if message.content == '!wz recTest':
            channel = client.get_channel(RECORD_CHANNEL_ID)
            if channel is None:
                print("Channel not found. Check your ID or bot's permissions.")
                await client.close()
                return

            print(f"Reading most recent message from: #{channel.name}")
            await message.channel.send("RECORD PARSER TEST: most recent message from: #" + channel.name + "\n")
            # Fetch all messages (as many as allowed)
            async for message in channel.history(limit=1, oldest_first=False):
                try:
                    if "Conflict level:" in message.content and "This Strike was aborted" not in message.content:
                        wz_funcs.recordTester(message,LOGFILE)
                except Exception as e:
                    wz_funcs.msgDecoderFail(message,LOGFILE,"main.py record exception handling: "+str(e))

        #wz match full channel record test
        if message.content == '!wz recTestFull':
            channel = client.get_channel(RECORD_CHANNEL_ID)
            if channel is None:
                print("Channel not found. Check your ID or bot's permissions.")
                await client.close()
                return

            print(f"Reading most recent message from: #{channel.name}")
            await message.channel.send("RECORD PARSER TEST: all messages in: #" + channel.name + "\n")
            # Fetch all messages (as many as allowed)
            async for message in channel.history(limit=None, oldest_first=True):
                try:
                    if "Conflict level:" in message.content and "This Strike was aborted" not in message.content:
                        wz_funcs.recordTester(message, LOGFILE)
                except Exception as e:
                    wz_funcs.msgDecoderFail(message, LOGFILE, "main.py record exception handling: " + str(e))


    #ignore all other messages
    else:
        return

client.run(DISCORD_TOKEN)





