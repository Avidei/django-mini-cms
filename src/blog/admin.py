import reversion
from django.contrib import admin
from .models import Header, Footer, Posts, Comment


# Register your models here.
@admin.register(Header)
class HeaderAdmin(admin.ModelAdmin):
    list_display = ("title",)

    def has_add_permission(self, request):
        return not Header.objects.exists()

@admin.register(Footer)
class FooterAdmin(admin.ModelAdmin):
    list_display = ("title","policy","copyright")

    def has_add_permission(self, request):
        if Footer.objects.exists():
            return False
        return True

# Simple Register
# admin.site.register(Posts)

@admin.register(Posts)
class PostsAdmin(reversion.admin.VersionAdmin):
        list_display = ["title",'preview','slug','author', 'published', 'status']
        list_filter = ('status','date_created','published','author')
        search_fields = ['title', 'body']
        prepopulated_fields = {'slug':('title','body')}
        raw_id_fields = ['author']
        date_hierarchy = 'published'
        ordering = ('status','-published',)
        show_facets = admin.ShowFacets.ALWAYS


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'post', 'created', 'active']
    list_filter = ['active', 'created', 'updated']
    search_fields = ['name', 'email', 'body']


