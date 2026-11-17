"""Real published links/categories, private-route exclusion, and article eligibility."""
from django.test import TestCase
from wagtail.models import Page,Site,PageViewRestriction
from home.models import HomePage,ContentIndexPage,BlogPage,TreatmentPage,ContentCategory
from home.studio_v4_reading_room import linked_reading,reading_room


class ReadingRoomContentTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        root=Page.get_first_root_node()
        cls.home=root.add_child(instance=HomePage(title='Reading test site',slug='reading-test'))
        Site.objects.update(is_default_site=False);Site.objects.create(hostname='testserver',root_page=cls.home,is_default_site=True)
        cls.blog=cls.home.add_child(instance=ContentIndexPage(title='Journal',slug='blog',index_kind='blog'))
        cls.treatments=cls.home.add_child(instance=ContentIndexPage(title='Treatments',slug='treatments',index_kind='treatments'))
        cls.current=cls.blog.add_child(instance=BlogPage(title='Current',slug='current'))
        cls.peer=cls.blog.add_child(instance=BlogPage(title='Published peer',slug='peer'))
        cls.guide=cls.treatments.add_child(instance=TreatmentPage(title='Published guide',slug='guide'))
        cls.draft=cls.blog.add_child(instance=BlogPage(title='Draft',slug='draft',live=False))
        cls.held=cls.blog.add_child(instance=BlogPage(title='Held',slug='held',noindex=True))
        cls.private=cls.blog.add_child(instance=BlogPage(title='Private',slug='private'))
        PageViewRestriction.objects.create(page=cls.private,restriction_type='password',password='fixture-only')

    def test_only_explicit_published_destinations_are_related(self):
        article={'html':''.join(f'<a href="{p.url}">{p.title}</a>'for p in [self.guide,self.peer,self.draft,self.held,self.private,self.current])+'<a href="https://elsewhere.example/blog/peer/">External</a>'}
        result=linked_reading(self.current,article)
        self.assertEqual([r['page'].pk for r in result],[self.peer.pk,self.guide.pk])
        self.assertEqual(result[0]['title'],self.peer.title)

    def test_shared_cms_categories_are_the_only_fallback(self):
        self.assertEqual(linked_reading(self.current,{}),[])
        category=ContentCategory.objects.create(name='Shared verified topic',slug='shared')
        self.current.categories.add(category);self.peer.categories.add(category);self.held.categories.add(category)
        self.current.save();self.peer.save();self.held.save()
        result=linked_reading(self.current,{})
        self.assertEqual([r['page'].pk for r in result],[self.peer.pk])

    def test_eligibility_does_not_replace_builder_or_short_articles(self):
        self.assertIsNone(reading_room({'page':self.current,'complete_article':{}}))
        self.assertIsNone(reading_room({'page':self.guide,'complete_article':{'toc':[{},{}]}}))
        self.assertIsNone(reading_room({'page':self.held,'complete_article':{'toc':[{},{}]}}))
        room=reading_room({'page':self.current,'complete_article':{'toc':[{'anchor':'one','title':'One'},{'anchor':'two','title':'Two'}]}})
        self.assertEqual(len(room['sections']),2)
