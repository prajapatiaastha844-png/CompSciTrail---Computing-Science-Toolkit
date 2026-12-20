from django.utils.text import slugify
from rest_framework import serializers
from .models import Category, LearningResource, Topic, Track
from .tagging import generate_resource_tags


class TopicSerializer(serializers.ModelSerializer):
    track_title = serializers.CharField(source="track.title", read_only=True)

    class Meta:
        model = Topic
        fields = ("id", "track", "track_title", "title", "difficulty", "order")


class TrackSerializer(serializers.ModelSerializer):
    topics = TopicSerializer(many=True, read_only=True)

    class Meta:
        model = Track
        fields = ("id", "slug", "title", "description", "order", "topics")


class CategorySerializer(serializers.ModelSerializer):
    resource_count = serializers.IntegerField(source="resources.count", read_only=True)

    class Meta:
        model = Category
        fields = ("id", "slug", "name", "description", "order", "resource_count")
        extra_kwargs = {"slug": {"required": False}}

    def validate(self, attrs):
        if not attrs.get("slug") and attrs.get("name"):
            attrs["slug"] = slugify(attrs["name"])
        return attrs


class LearningResourceSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    auto_tag = serializers.BooleanField(write_only=True, required=False, default=True)

    class Meta:
        model = LearningResource
        fields = (
            "id",
            "category",
            "category_name",
            "track",
            "title",
            "slug",
            "resource_type",
            "difficulty",
            "summary",
            "content",
            "pdf_file",
            "video_url",
            "external_url",
            "tags",
            "view_count",
            "is_published",
            "auto_tag",
            "created_at",
            "updated_at",
        )
        extra_kwargs = {"slug": {"required": False}}

    def _apply_auto_tags(self, validated_data, instance=None):
        auto_tag = validated_data.pop("auto_tag", True)
        explicit_tags = validated_data.get("tags")
        if auto_tag and not explicit_tags:
            category = validated_data.get("category") or (instance.category if instance else None)
            validated_data["tags"] = generate_resource_tags(
                title=validated_data.get("title", getattr(instance, "title", "")),
                summary=validated_data.get("summary", getattr(instance, "summary", "")),
                content=validated_data.get("content", getattr(instance, "content", "")),
                category_name=category.name if category else "",
            )

    def validate(self, attrs):
        if not attrs.get("slug") and attrs.get("title"):
            attrs["slug"] = slugify(attrs["title"])
        return attrs

    def create(self, validated_data):
        self._apply_auto_tags(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        self._apply_auto_tags(validated_data, instance=instance)
        return super().update(instance, validated_data)
