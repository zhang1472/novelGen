from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any
from uuid import UUID, uuid4
from enum import Enum
from datetime import datetime
from src.core.models.chekhov import ChekhovRegister
from src.core.models.time import TimeLedger
from src.core.models.graph import RelationshipGraph
from src.core.models.world import WorldBible
from src.core.models.character import CharacterProfile


class EntityType(str, Enum):
    """实体类型枚举"""

    CHARACTER = "character"
    ITEM = "item"
    LOCATION = "location"
    EVENT = "event"
    ORGANIZATION = "organization"
    CONCEPT = "concept"


class Entity(BaseModel):
    """通用实体模型，用于跟踪小说中的各种实体"""

    id: UUID = Field(default_factory=uuid4)
    name: str
    entity_type: EntityType
    description: str = ""
    aliases: List[str] = Field(default_factory=list)  # 别名，如"Bob"和"Robert"
    first_mentioned: int = 0  # 首次出现的章节
    last_mentioned: int = 0  # 最后出现的章节
    status: str = "active"  # 状态：active, inactive, destroyed等
    properties: Dict[str, Any] = Field(default_factory=dict)  # 特定实体的额外属性
    tags: List[str] = Field(
        default_factory=list
    )  # 标签，如"important", "magical", "weapon"
    related_entities: List[UUID] = Field(default_factory=list)  # 相关实体ID列表


class EntityStateRegister(BaseModel):
    """实体状态注册表，跟踪所有实体的状态变化"""

    entities: Dict[UUID, Entity] = Field(default_factory=dict)  # 所有实体
    name_to_id: Dict[str, UUID] = Field(
        default_factory=dict
    )  # 名称到ID的映射，便于查找

    def add_entity(self, entity: Entity) -> UUID:
        """添加新实体"""
        self.entities[entity.id] = entity
        self.name_to_id[entity.name.lower()] = entity.id
        for alias in entity.aliases:
            self.name_to_id[alias.lower()] = entity.id
        return entity.id

    def get_entity(self, entity_id: UUID) -> Optional[Entity]:
        """通过ID获取实体"""
        return self.entities.get(entity_id)

    def get_entity_by_name(self, name: str) -> Optional[Entity]:
        """通过名称获取实体（包括别名）"""
        entity_id = self.name_to_id.get(name.lower())
        if entity_id:
            return self.get_entity(entity_id)
        return None

    def update_entity_status(self, entity_id: UUID, status: str, chapter: int):
        """更新实体状态"""
        entity = self.get_entity(entity_id)
        if entity:
            entity.status = status
            entity.last_mentioned = chapter

    def update_entity_properties(
        self, entity_id: UUID, properties: Dict[str, Any], chapter: int
    ):
        """更新实体属性"""
        entity = self.get_entity(entity_id)
        if entity:
            entity.properties.update(properties)
            entity.last_mentioned = chapter


class Scene(BaseModel):
    """场景模型，用于详细规划章节内容"""

    id: UUID = Field(default_factory=uuid4)
    scene_number: int
    title: str = ""
    setting: str = ""  # 场景发生地点
    time: str = ""  # 时间设定
    pov_character: str = ""  # 视角角色
    goal: str = ""  # 场景目标
    conflict: str = ""  # 场景冲突
    emotional_beat: str = ""  # 情感基调
    outcome: str = ""  # 场景结果
    characters_involved: List[str] = Field(default_factory=list)  # 涉及角色
    items_present: List[UUID] = Field(default_factory=list)  # 出现场景的物品
    locations_used: List[UUID] = Field(default_factory=list)  # 使用的地点
    plot_advancement: str = ""  # 推进的情节点
    thematic_elements: List[str] = Field(default_factory=list)  # 主题元素
    chapter_number: int = 0  # 所属章节


class ChapterPlan(BaseModel):
    """章节规划模型"""

    chapter_number: int
    title: str = ""
    summary: str = ""
    scenes: List[Scene] = Field(default_factory=list)
    goals: List[str] = Field(default_factory=list)  # 本章要达成的目标
    conflicts: List[str] = Field(default_factory=list)  # 本章的主要冲突
    character_developments: Dict[str, str] = Field(default_factory=dict)  # 角色发展
    plot_points: List[str] = Field(default_factory=list)  # 情节要点
    emotional_arc: str = ""  # 情感弧线


class LongTermPlan(BaseModel):
    """长期规划模型"""

    total_chapters: int
    overall_arc: str = ""  # 整体故事弧线
    character_arcs: Dict[str, str] = Field(default_factory=dict)  # 角色发展弧线
    major_plot_points: List[Dict[str, Any]] = Field(default_factory=list)  # 主要情节点
    thematic_elements: List[str] = Field(default_factory=list)  # 主题元素
    chapter_plans: List[ChapterPlan] = Field(default_factory=list)  # 章节规划列表


class EventTimeline(BaseModel):
    """事件时间线模型"""

    events: List[Dict] = Field(default_factory=list)  # 事件列表

    def add_event(
        self,
        chapter: int,
        event_type: str,
        description: str,
        timestamp: Optional[datetime] = None,
        entities_involved: Optional[List[UUID]] = None,
        related_chapters: Optional[List[int]] = None,
    ):
        """添加事件到时间线"""
        if timestamp is None:
            timestamp = datetime.now()

        event = {
            "id": str(uuid4()),
            "chapter": chapter,
            "event_type": event_type,
            "description": description,
            "timestamp": timestamp,
            "entities_involved": entities_involved or [],
            "related_chapters": related_chapters or [],
        }
        self.events.append(event)

    def get_events_by_chapter(self, chapter: int) -> List[Dict]:
        """获取特定章节的事件"""
        return [event for event in self.events if event["chapter"] == chapter]

    def get_events_by_type(self, event_type: str) -> List[Dict]:
        """获取特定类型的事件"""
        return [event for event in self.events if event["event_type"] == event_type]


class EnhancedGlobalState(BaseModel):
    """增强的全局状态模型"""

    # 保留原有组件
    chekhov_register: ChekhovRegister = Field(default_factory=ChekhovRegister)
    time_ledger: TimeLedger = Field(default_factory=TimeLedger)
    relationship_graph: RelationshipGraph = Field(default_factory=RelationshipGraph)
    world_bible: WorldBible = Field(default_factory=WorldBible)
    characters: List[CharacterProfile] = Field(default_factory=list)

    # 新增组件
    entity_register: EntityStateRegister = Field(
        default_factory=EntityStateRegister
    )  # 实体注册表
    long_term_plan: LongTermPlan = Field(default_factory=LongTermPlan)  # 长期规划
    current_timeline: EventTimeline = Field(default_factory=EventTimeline)  # 当前时间线
    chapter_plans: Dict[int, ChapterPlan] = Field(default_factory=dict)  # 章节规划

    def get_character(self, name: str) -> Optional[CharacterProfile]:
        """获取角色（保留原有方法）"""
        for char in self.characters:
            if char.name == name:
                return char
        return None

    def add_character_profile(self, profile: CharacterProfile):
        """添加角色档案"""
        # 如果角色不存在，则添加
        if not self.get_character(profile.name):
            self.characters.append(profile)

            # 同时在实体注册表中添加角色实体
            character_entity = Entity(
                name=profile.name,
                entity_type=EntityType.CHARACTER,
                description=f"A character with {profile.traits} traits",
                first_mentioned=self.time_ledger.story_time_days,
                last_mentioned=self.time_ledger.story_time_days,
                properties={
                    "traits": profile.traits.dict(),
                    "voice": profile.voice.speech_patterns,
                    "hidden_agenda": profile.hidden_agenda,
                },
            )
            self.entity_register.add_entity(character_entity)

    def add_item(
        self,
        name: str,
        description: str,
        chapter: int,
        location: Optional[str] = None,
        owner: Optional[str] = None,
    ) -> UUID:
        """添加物品到实体注册表"""
        item_entity = Entity(
            name=name,
            entity_type=EntityType.ITEM,
            description=description,
            first_mentioned=chapter,
            last_mentioned=chapter,
            properties={"current_location": location, "owner": owner},
            tags=["item"],
        )
        return self.entity_register.add_entity(item_entity)

    def add_location(self, name: str, description: str, chapter: int) -> UUID:
        """添加地点到实体注册表"""
        location_entity = Entity(
            name=name,
            entity_type=EntityType.LOCATION,
            description=description,
            first_mentioned=chapter,
            last_mentioned=chapter,
            tags=["location"],
        )
        return self.entity_register.add_entity(location_entity)

    def record_event(
        self,
        chapter: int,
        event_type: str,
        description: str,
        entities_involved: Optional[List[UUID]] = None,
    ):
        """记录事件到时间线"""
        self.current_timeline.add_event(
            chapter=chapter,
            event_type=event_type,
            description=description,
            entities_involved=entities_involved or [],
            related_chapters=[chapter],
        )
