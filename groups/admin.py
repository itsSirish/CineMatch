from django.contrib import admin
from .models import GroupSession, GroupMember


@admin.register(GroupSession)
class GroupSessionAdmin(admin.ModelAdmin):
    list_display = ['code', 'creator', 'created_at', 'is_active', 'member_count']
    list_filter = ['is_active', 'created_at']
    search_fields = ['code', 'creator__username']
    readonly_fields = ['created_at']

    def member_count(self, obj):
        return obj.members.count()
    member_count.short_description = 'Members'


@admin.register(GroupMember)
class GroupMemberAdmin(admin.ModelAdmin):
    list_display = ['user', 'group', 'joined_at']
    list_filter = ['joined_at']
    search_fields = ['user__username', 'group__code']
    readonly_fields = ['joined_at']
