import discord
from discord import app_commands
from discord.ext import commands
import wavelink
from typing import Optional
import re

class Music(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.Cog.listener()
    async def on_wavelink_node_ready(self, payload: wavelink.NodeReadyEventPayload):
        print(f'Wavelink Node {payload.node.identifier} is ready!')
    
    @commands.Cog.listener()
    async def on_wavelink_track_start(self, payload: wavelink.TrackStartEventPayload):
        player: wavelink.Player = payload.player
        track: wavelink.Playable = payload.track
        
        if player.channel:
            embed = discord.Embed(
                title="🎵 Now Playing",
                description=f"**{track.title}**",
                color=discord.Color.blue()
            )
            if track.author:
                embed.add_field(name="Artist", value=track.author, inline=True)
            if track.length:
                duration_min = track.length // 60000
                duration_sec = (track.length % 60000) // 1000
                embed.add_field(name="Duration", value=f"{duration_min}:{duration_sec:02d}", inline=True)
            if track.source:
                embed.add_field(name="Source", value=track.source.capitalize(), inline=True)
            if track.artwork:
                embed.set_thumbnail(url=track.artwork)
            
            await player.channel.send(embed=embed)
    
    @commands.Cog.listener()
    async def on_wavelink_track_end(self, payload: wavelink.TrackEndEventPayload):
        player: wavelink.Player = payload.player
        
        if not player.queue.is_empty:
            next_track = await player.queue.get_wait()
            await player.play(next_track)
    
    @app_commands.command(name='play', description='Play a song from YouTube or Spotify')
    @app_commands.describe(query='Song name, URL (YouTube/Spotify) to play')
    async def play(self, interaction: discord.Interaction, query: str):
        if not interaction.user.voice:
            await interaction.response.send_message("❌ You must be in a voice channel to use this command!", ephemeral=True)
            return
        
        await interaction.response.defer()
        
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player:
            try:
                player = await interaction.user.voice.channel.connect(cls=wavelink.Player, self_deaf=True)
            except Exception as e:
                await interaction.followup.send(f"❌ Failed to connect to voice channel: {str(e)}")
                return
        
        player.channel = interaction.channel
        
        try:
            spotify_url_pattern = re.compile(r'https?://open\.spotify\.com/(track|album|playlist)/([a-zA-Z0-9]+)')
            
            if spotify_url_pattern.match(query):
                tracks = await wavelink.Playable.search(query)
            elif query.startswith('http'):
                tracks = await wavelink.Playable.search(query)
            else:
                tracks = await wavelink.Playable.search(query, source=wavelink.TrackSource.YouTube)
            
            if not tracks:
                await interaction.followup.send("❌ No results found!")
                return
            
            if isinstance(tracks, wavelink.Playlist):
                for track in tracks.tracks:
                    await player.queue.put_wait(track)
                
                embed = discord.Embed(
                    title="📑 Playlist Added",
                    description=f"**{tracks.name}**\nAdded {len(tracks.tracks)} tracks to queue",
                    color=discord.Color.green()
                )
                await interaction.followup.send(embed=embed)
            else:
                track = tracks[0]
                await player.queue.put_wait(track)
                
                if player.playing:
                    duration_min = track.length // 60000
                    duration_sec = (track.length % 60000) // 1000
                    
                    embed = discord.Embed(
                        title="🎵 Added to Queue",
                        description=f"**{track.title}**",
                        color=discord.Color.green()
                    )
                    if track.author:
                        embed.add_field(name="Artist", value=track.author, inline=True)
                    embed.add_field(name="Duration", value=f"{duration_min}:{duration_sec:02d}", inline=True)
                    embed.add_field(name="Position", value=str(len(player.queue)), inline=True)
                    if track.artwork:
                        embed.set_thumbnail(url=track.artwork)
                    await interaction.followup.send(embed=embed)
            
            if not player.playing and not player.queue.is_empty:
                next_track = await player.queue.get_wait()
                await player.play(next_track)
        
        except Exception as e:
            await interaction.followup.send(f"❌ An error occurred: {str(e)}")
    
    @app_commands.command(name='pause', description='Pause the current song')
    async def pause(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player or not player.playing:
            await interaction.response.send_message("❌ Nothing is playing!", ephemeral=True)
            return
        
        await player.pause(True)
        embed = discord.Embed(
            title="⏸️ Paused",
            description="Music has been paused",
            color=discord.Color.orange()
        )
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='resume', description='Resume the paused song')
    async def resume(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player or not player.paused:
            await interaction.response.send_message("❌ Nothing is paused!", ephemeral=True)
            return
        
        await player.pause(False)
        embed = discord.Embed(
            title="▶️ Resumed",
            description="Music has been resumed",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='stop', description='Stop the music and clear the queue')
    async def stop(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player:
            await interaction.response.send_message("❌ Not connected to a voice channel!", ephemeral=True)
            return
        
        player.queue.clear()
        await player.disconnect()
        
        embed = discord.Embed(
            title="⏹️ Stopped",
            description="Music stopped and queue cleared",
            color=discord.Color.red()
        )
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='skip', description='Skip the current song')
    async def skip(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player or not player.playing:
            await interaction.response.send_message("❌ Nothing is playing!", ephemeral=True)
            return
        
        current_track = player.current
        await player.skip(force=True)
        
        if player.queue:
            embed = discord.Embed(
                title="⏭️ Skipped",
                description=f"Skipped **{current_track.title if current_track else 'Unknown'}**",
                color=discord.Color.blue()
            )
        else:
            embed = discord.Embed(
                title="⏭️ Skipped",
                description=f"Skipped **{current_track.title if current_track else 'Unknown'}**\nQueue is empty",
                color=discord.Color.orange()
            )
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='queue', description='View the current music queue')
    async def queue_command(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player:
            await interaction.response.send_message("❌ Not connected to a voice channel!", ephemeral=True)
            return
        
        embed = discord.Embed(
            title="🎵 Music Queue",
            color=discord.Color.blue()
        )
        
        if player.current:
            current = player.current
            duration_min = current.length // 60000
            duration_sec = (current.length % 60000) // 1000
            embed.add_field(
                name="Now Playing",
                value=f"**{current.title}**\n{current.author} • {duration_min}:{duration_sec:02d}",
                inline=False
            )
        
        if player.queue:
            queue_list = []
            for i, track in enumerate(list(player.queue)[:10], 1):
                duration_min = track.length // 60000
                duration_sec = (track.length % 60000) // 1000
                queue_list.append(f"`{i}.` **{track.title}** • {duration_min}:{duration_sec:02d}")
            
            embed.add_field(
                name=f"Up Next ({len(player.queue)} tracks)",
                value="\n".join(queue_list),
                inline=False
            )
        else:
            embed.add_field(name="Up Next", value="Queue is empty", inline=False)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='nowplaying', description='Show the currently playing song')
    async def nowplaying(self, interaction: discord.Interaction):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player or not player.current:
            await interaction.response.send_message("❌ Nothing is playing!", ephemeral=True)
            return
        
        track = player.current
        duration_min = track.length // 60000
        duration_sec = (track.length % 60000) // 1000
        
        embed = discord.Embed(
            title="🎵 Now Playing",
            description=f"**{track.title}**",
            color=discord.Color.blue()
        )
        if track.author:
            embed.add_field(name="Artist", value=track.author, inline=True)
        embed.add_field(name="Duration", value=f"{duration_min}:{duration_sec:02d}", inline=True)
        if track.source:
            embed.add_field(name="Source", value=track.source.capitalize(), inline=True)
        if track.artwork:
            embed.set_thumbnail(url=track.artwork)
        
        await interaction.response.send_message(embed=embed)
    
    @app_commands.command(name='volume', description='Set the player volume')
    @app_commands.describe(volume='Volume level (1-100)')
    async def volume(self, interaction: discord.Interaction, volume: int):
        player: Optional[wavelink.Player] = interaction.guild.voice_client
        
        if not player:
            await interaction.response.send_message("❌ Not connected to a voice channel!", ephemeral=True)
            return
        
        if volume < 1 or volume > 100:
            await interaction.response.send_message("❌ Volume must be between 1 and 100!", ephemeral=True)
            return
        
        await player.set_volume(volume)
        embed = discord.Embed(
            title="🔊 Volume Set",
            description=f"Volume set to **{volume}%**",
            color=discord.Color.green()
        )
        await interaction.response.send_message(embed=embed)

async def setup(bot):
    await bot.add_cog(Music(bot))
