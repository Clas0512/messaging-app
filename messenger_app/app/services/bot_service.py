"""
Bot Service Module.

Business logic for bot configuration and feature management.
"""

from typing import Optional, List

from ..database import (
    get_session,
    Bot,
    BotConfig,
    BotFeature,
    Feature,
    Group,
    User,
)
from ..models.bot import BotModel, BotFeatureModel, BotTypeEnum


class BotService:
    """
    Service for bot-related operations.
    
    Provides methods for creating, configuring, and managing
    bots within groups.
    """
    
    @staticmethod
    def create_bot(
        owner_id: int,
        group_id: int,
        name: str,
        description: Optional[str] = None,
        bot_type: BotTypeEnum = BotTypeEnum.CUSTOM,
    ) -> Optional[BotModel]:
        """
        Create a new bot in a group.
        
        Args:
            owner_id: Owner's user ID.
            group_id: Group ID.
            name: Bot name.
            description: Bot description.
            bot_type: Type of bot.
        
        Returns:
            BotModel or None.
        """
        with get_session() as session:
            # Verify group exists
            group = session.query(Group).filter_by(id=group_id).first()
            if not group:
                return None
            
            bot = Bot(
                name=name,
                description=description,
                bot_type=bot_type.value,
                group_id=group_id,
                owner_id=owner_id,
            )
            session.add(bot)
            session.flush()
            
            # Create default config
            config = BotConfig(
                bot_id=bot.id,
                command_prefix="!",
                respond_to_mentions=True,
                respond_to_commands=True,
                log_actions=True,
            )
            session.add(config)
            session.commit()
            
            return _bot_to_model(bot)
    
    @staticmethod
    def get_bot(bot_id: int) -> Optional[BotModel]:
        """
        Get a bot by ID.
        
        Args:
            bot_id: Bot ID.
        
        Returns:
            BotModel or None.
        """
        with get_session() as session:
            bot = session.query(Bot).filter_by(id=bot_id).first()
            if not bot:
                return None
            
            return _bot_to_model(bot)
    
    @staticmethod
    def get_group_bots(group_id: int) -> List[BotModel]:
        """
        Get all bots in a group.
        
        Args:
            group_id: Group ID.
        
        Returns:
            List of BotModel.
        """
        with get_session() as session:
            bots = session.query(Bot).filter_by(group_id=group_id, is_active=True).all()
            return [_bot_to_model(b) for b in bots]
    
    @staticmethod
    def update_bot(
        bot_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        avatar_path: Optional[str] = None,
        config: Optional[str] = None,
    ) -> Optional[BotModel]:
        """
        Update bot details.
        
        Args:
            bot_id: Bot ID.
            name: New name.
            description: New description.
            avatar_path: New avatar path.
            config: New config JSON.
        
        Returns:
            Updated BotModel or None.
        """
        with get_session() as session:
            bot = session.query(Bot).filter_by(id=bot_id).first()
            if not bot:
                return None
            
            if name is not None:
                bot.name = name
            if description is not None:
                bot.description = description
            if avatar_path is not None:
                bot.avatar_path = avatar_path
            if config is not None:
                bot.config = config
            
            session.commit()
            return _bot_to_model(bot)
    
    @staticmethod
    def update_bot_config(
        bot_id: int,
        command_prefix: Optional[str] = None,
        respond_to_mentions: Optional[bool] = None,
        respond_to_commands: Optional[bool] = None,
        log_actions: Optional[bool] = None,
        custom_settings: Optional[str] = None,
    ) -> bool:
        """
        Update bot configuration settings.
        
        Args:
            bot_id: Bot ID.
            command_prefix: Command prefix (e.g., "!").
            respond_to_mentions: Whether to respond to mentions.
            respond_to_commands: Whether to respond to commands.
            log_actions: Whether to log actions.
            custom_settings: Custom settings JSON.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            config = session.query(BotConfig).filter_by(bot_id=bot_id).first()
            if not config:
                return False
            
            if command_prefix is not None:
                config.command_prefix = command_prefix
            if respond_to_mentions is not None:
                config.respond_to_mentions = respond_to_mentions
            if respond_to_commands is not None:
                config.respond_to_commands = respond_to_commands
            if log_actions is not None:
                config.log_actions = log_actions
            if custom_settings is not None:
                config.custom_settings = custom_settings
            
            session.commit()
            return True
    
    @staticmethod
    def get_available_features() -> List[BotFeatureModel]:
        """
        Get all available bot features.
        
        Returns:
            List of BotFeatureModel.
        """
        with get_session() as session:
            features = session.query(Feature).filter_by(is_active=True).all()
            return [_feature_to_model(f) for f in features]
    
    @staticmethod
    def enable_feature(bot_id: int, feature_id: int, config: Optional[str] = None) -> bool:
        """
        Enable a feature for a bot.
        
        Args:
            bot_id: Bot ID.
            feature_id: Feature ID.
            config: Feature-specific config JSON.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            # Check if already exists
            existing = session.query(BotFeature).filter_by(
                bot_id=bot_id,
                feature_id=feature_id,
            ).first()
            
            if existing:
                existing.enabled = True
                if config is not None:
                    existing.config = config
            else:
                bf = BotFeature(
                    bot_id=bot_id,
                    feature_id=feature_id,
                    enabled=True,
                    config=config,
                )
                session.add(bf)
            
            session.commit()
            return True
    
    @staticmethod
    def disable_feature(bot_id: int, feature_id: int) -> bool:
        """
        Disable a feature for a bot.
        
        Args:
            bot_id: Bot ID.
            feature_id: Feature ID.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            bf = session.query(BotFeature).filter_by(
                bot_id=bot_id,
                feature_id=feature_id,
            ).first()
            
            if not bf:
                return False
            
            bf.enabled = False
            session.commit()
            return True
    
    @staticmethod
    def get_bot_features(bot_id: int) -> List[BotFeatureModel]:
        """
        Get all features for a bot with their enabled state.
        
        Args:
            bot_id: Bot ID.
        
        Returns:
            List of BotFeatureModel.
        """
        with get_session() as session:
            bot = session.query(Bot).filter_by(id=bot_id).first()
            if not bot:
                return []
            
            features = []
            for feat in bot.features:
                fm = _feature_to_model(feat)
                # Check enabled state from association
                bf = session.query(BotFeature).filter_by(
                    bot_id=bot_id,
                    feature_id=feat.id,
                ).first()
                if bf:
                    fm.enabled = bf.enabled
                    fm.config = bf.config
                features.append(fm)
            
            return features
    
    @staticmethod
    def delete_bot(bot_id: int) -> bool:
        """
        Delete (deactivate) a bot.
        
        Args:
            bot_id: Bot ID.
        
        Returns:
            bool: Success.
        """
        with get_session() as session:
            bot = session.query(Bot).filter_by(id=bot_id).first()
            if not bot:
                return False
            
            bot.is_active = False
            session.commit()
            return True


def _bot_to_model(bot: Bot) -> BotModel:
    """Convert database Bot to BotModel."""
    owner_name = None
    if bot.owner:
        owner_name = bot.owner.profile.nickname if bot.owner.profile else bot.owner.username
    
    group_name = bot.group.name if bot.group else None
    
    # Get config
    config = None
    command_prefix = "!"
    respond_to_mentions = True
    respond_to_commands = True
    log_actions = True
    
    if bot.bot_config:
        config = bot.bot_config
        command_prefix = config.command_prefix
        respond_to_mentions = config.respond_to_mentions
        respond_to_commands = config.respond_to_commands
        log_actions = config.log_actions
    
    return BotModel(
        id=bot.id,
        name=bot.name,
        description=bot.description,
        avatar_path=bot.avatar_path,
        bot_type=BotTypeEnum(bot.bot_type.value),
        group_id=bot.group_id,
        owner_id=bot.owner_id,
        is_active=bot.is_active,
        is_public=bot.is_public,
        config=bot.config,
        created_at=bot.created_at,
        updated_at=bot.updated_at,
        owner_name=owner_name,
        group_name=group_name,
        command_prefix=command_prefix,
        respond_to_mentions=respond_to_mentions,
        respond_to_commands=respond_to_commands,
        log_actions=log_actions,
    )


def _feature_to_model(feature: Feature) -> BotFeatureModel:
    """Convert database Feature to BotFeatureModel."""
    return BotFeatureModel(
        id=feature.id,
        name=feature.name,
        description=feature.description,
        feature_type=feature.feature_type,
        default_config=feature.default_config,
        is_active=feature.is_active,
    )
