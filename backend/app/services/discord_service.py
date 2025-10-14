import asyncio
import hashlib
import os

import discord

from app.database import deals_collection


class DiscordService:
    def __init__(self):
        self.client = None
        self.guild_id = (
            int(os.getenv("DISCORD_GUILD_ID"))
            if os.getenv("DISCORD_GUILD_ID")
            else None
        )
        self.category_id = (
            int(os.getenv("DISCORD_CATEGORY_ID"))
            if os.getenv("DISCORD_CATEGORY_ID")
            else None
        )
        self.agent_role_id = (
            int(os.getenv("DISCORD_AGENT_ROLE_ID"))
            if os.getenv("DISCORD_AGENT_ROLE_ID")
            else None
        )
        self.discord_loop = None

    def set_discord_loop(self, loop):
        """Set the Discord bot's event loop"""
        self.discord_loop = loop

    def handle_deal_confirmation_sync(
        self, seller_username: str, buyer_username: str, deal_id: str
    ):
        """Thread-safe wrapper to schedule Discord operations"""
        if not self.discord_loop or not self.client:
            print("Discord service not ready")
            return

        # Schedule the coroutine in the Discord bot's event loop
        asyncio.run_coroutine_threadsafe(
            self._create_discord_channel(seller_username, buyer_username, deal_id),
            self.discord_loop,
        )

    async def _create_discord_channel(
        self, seller_username: str, buyer_username: str, deal_id: str
    ):
        """Internal method that runs in Discord's event loop"""
        try:
            if not all(
                [self.client, self.guild_id, self.category_id, self.agent_role_id]
            ):
                print("Discord service not properly configured")
                return

            hash_suffix = hashlib.md5(deal_id.encode()).hexdigest()[:6]
            channel_name = f"{seller_username}-{buyer_username}-{hash_suffix}"

            guild = self.client.get_guild(self.guild_id)
            if not guild:
                print(f"Guild {self.guild_id} not found")
                return

            category = guild.get_channel(self.category_id)

            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                guild.get_role(self.agent_role_id): discord.PermissionOverwrite(
                    read_messages=True, send_messages=True
                ),
            }

            channel = await guild.create_text_channel(
                channel_name, category=category, overwrites=overwrites
            )

            # Add users to channel
            await self._add_users_to_channel(channel, seller_username, buyer_username)

            # Store channel ID in database
            deals_collection.update_one(
                {"deal_id": deal_id}, {"$set": {"discord_channel_id": channel.id}}
            )
            print(f"Created Discord channel: {channel.name}")

        except Exception as e:
            print(f"Error creating Discord channel: {e}")

    async def _add_users_to_channel(
        self, channel, seller_username: str, buyer_username: str
    ):
        """Add seller and buyer to the channel"""
        guild = channel.guild

        # Remove @ if present and try different username formats
        seller_clean = seller_username.lstrip("@").lower()
        buyer_clean = buyer_username.lstrip("@").lower()

        seller = None
        buyer = None

        # Try to find users by display name or username
        for member in guild.members:
            if (
                member.display_name.lower() == seller_clean
                or member.name.lower() == seller_clean
            ):
                seller = member
            if (
                member.display_name.lower() == buyer_clean
                or member.name.lower() == buyer_clean
            ):
                buyer = member

        if seller:
            await channel.set_permissions(
                seller, read_messages=True, send_messages=True
            )
            print(f"Added seller {seller.display_name} to channel")
        else:
            print(f"Seller {seller_username} not found in guild")

        if buyer:
            await channel.set_permissions(buyer, read_messages=True, send_messages=True)
            print(f"Added buyer {buyer.display_name} to channel")
        else:
            print(f"Buyer {buyer_username} not found in guild")


discord_service = DiscordService()
