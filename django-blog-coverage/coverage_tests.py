from django.test import TestCase

from blog.models import BlogPost
from blog.utils import normalize_title, build_slug, excerpt, word_count
from blog.services import calculate_reading_time, engagement_tier, can_archive


class BlogCoverageTests(TestCase):
    def test_normalize_title_valid_input(self):
        t1 = normalize_title("test title")
        t2 = normalize_title(" test title")
        t3 = normalize_title("   test title")
        t4 = normalize_title("test\ttitle")
        t5 = normalize_title("test title ")
        t6 = normalize_title("test title   ")

        self.assertEqual(t1, "Test Title")
        self.assertEqual(t2, "Test Title")
        self.assertEqual(t3, "Test Title")
        self.assertEqual(t4, "Test Title")
        self.assertEqual(t5, "Test Title")
        self.assertEqual(t6, "Test Title")

    def test_normalize_title_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "title cannot be None"):
            normalize_title(None)

        with self.assertRaisesMessage(ValueError, "title cannot be empty"):
            normalize_title(" ")

    def test_build_slug_valid_input(self):
        s1 = build_slug("TEST TITLE")
        s2 = build_slug("TEST  TITLE   SLUG")
        s3 = build_slug("!#? test%@title")

        self.assertEqual(s1, "test-title")
        self.assertEqual(s2, "test-title-slug")
        self.assertEqual(s3, "test-title")

    def test_build_slug_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "slug cannot be empty"):
            build_slug("@?!?!!")

    def test_excerpt_valid_input(self):
        t1 = excerpt("i am a tree", 4)
        t2 = excerpt("this is a test", 5)
        t3 = excerpt("once upon a time i was a tree and i used to jump off other trees", 8)
        t4 = excerpt("")

        self.assertEqual(t1, "i am a tree")
        self.assertEqual(t2, "this is a test")
        self.assertEqual(t3, "once upon a time i was a tree...")
        self.assertEqual(t4, "")

    def test_excerpt_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "limit must be positive"):
            excerpt("sample text for testing excerpt", 0)
        with self.assertRaisesMessage(ValueError, "limit must be positive"):
            excerpt("sample text for testing excerpt", -1)

        with self.assertRaisesMessage(ValueError, "text cannot be None"):
            excerpt(None, 4)

    def test_word_count_valid_input(self):
        c1 = word_count("this is a short text for testing")
        c2 = word_count("this is a minimum length text for testing the word count method and we hope it returns the right number")
        long_text = """
        "You don't have to be French to enjoy a decent red wine," Charles Jousselin de Gruse used to tell his foreign guests whenever he entertained them in Paris. "But you do have to be French to recognize one," he would add with a laugh.

After a lifetime in the French diplomatic corps, the Count de Gruse lived with his wife in an elegant townhouse on Quai Voltaire. He was a likeable man, cultivated of course, with a well-deserved reputation as a generous host and an amusing raconteur.

This evening's guests were all European and all equally convinced that immigration was at the root of Europe's problems. Charles de Gruse said nothing. He had always concealed his contempt for such ideas. And, in any case, he had never much cared for these particular guests.

The first of the red Bordeaux was being served with the veal, and one of the guests turned to de Gruse.

"Come on, Charles, it's simple arithmetic. Nothing to do with race or colour. You must've had bags of experience of this sort of thing. What d'you say?"

"Yes, General. Bags!"

Without another word, de Gruse picked up his glass and introduced his bulbous, winey nose. After a moment he looked up with watery eyes.

"A truly full-bodied Bordeaux," he said warmly, "a wine among wines."

The four guests held their glasses to the light and studied their blood-red contents. They all agreed that it was the best wine they had ever tasted.

One by one the little white lights along the Seine were coming on, and from the first-floor windows you could see the brightly lit bateaux-mouches passing through the arches of the Pont du Carrousel. The party moved on to a dish of game served with a more vigorous claret.

"Can you imagine," asked de Gruse, as the claret was poured, "that there are people who actually serve wines they know nothing about?"

"Really?" said one of the guests, a German politician.

"Personally, before I uncork a bottle I like to know what's in it."

"But how? How can anyone be sure?"

"I like to hunt around the vineyards. Take this place I used to visit in Bordeaux. I got to know the winegrower there personally. That's the way to know what you're drinking."""
        c3 = word_count(long_text)

        self.assertEqual(c1, 7)
        self.assertEqual(c2, 20)
        self.assertEqual(c3,379)

    def test_word_count_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "text cannot be None"):
            word_count(None)


    def test_calculate_reading_time_valid_input(self):
        t1 = calculate_reading_time("", 10)
        t2 = calculate_reading_time("", 100000)
        two_hundred_word_text = "Artificial intelligence has become one of the most influential technologies of the modern era, transforming the way people work, learn, and communicate. From virtual assistants that answer questions to recommendation systems that suggest movies and music, AI is integrated into many aspects of everyday life. Businesses use intelligent algorithms to analyze customer behavior, improve decision-making, and automate repetitive tasks, allowing employees to focus on more creative and strategic work. In healthcare, AI supports doctors by analyzing medical images, predicting disease risks, and assisting in the development of personalized treatment plans. Educational platforms use adaptive learning systems to provide students with customized lessons based on their strengths and weaknesses. Despite these benefits, the rapid growth of artificial intelligence also raises important ethical concerns, including data privacy, algorithmic bias, and the impact of automation on employment. Governments, researchers, and technology companies continue to discuss regulations and best practices to ensure AI is developed responsibly. As the technology evolves, understanding its capabilities and limitations becomes increasingly important for individuals and organizations alike. Rather than replacing human intelligence entirely, artificial intelligence is most effective when it complements human creativity, critical thinking, and emotional understanding. Its future will depend not only on technological innovation but also on thoughtful collaboration between engineers, policymakers, educators, and society as a whole."
        t3 = calculate_reading_time(two_hundred_word_text)
        t4 = calculate_reading_time(two_hundred_word_text, 60)
        t5 = calculate_reading_time(two_hundred_word_text, 10000)

        self.assertEqual(t1, 1)
        self.assertEqual(t2, 1)
        self.assertEqual(t3, 2)
        self.assertEqual(t4, 4)
        self.assertEqual(t5, 1)

    def test_calculate_reading_time_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "words_per_minute must be positive"):
            calculate_reading_time("test text", -1)

    def test_engagement_tier_valid_input(self):
        t1 = engagement_tier(99,9, 1)
        t2 = engagement_tier(99,10, 1)
        t3 = engagement_tier(100, 9, 1)
        t4 = engagement_tier(100, 100, 1)

        self.assertEqual(t1, "new")
        self.assertEqual(t2, "growing")
        self.assertEqual(t3, "growing")
        self.assertEqual(t4, "featured")

    def test_engagement_tier_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "views cannot be negative"):
            engagement_tier(-1, 10,10)
        with self.assertRaisesMessage(ValueError, "likes cannot be negative"):
            engagement_tier(10,-1,10)
        with self.assertRaisesMessage(ValueError, "comments cannot be negative"):
            engagement_tier(10,10,-1)

    def test_can_archive_valid_input(self):
        b1 = can_archive("draft", 10)
        b2 = can_archive("draft", 9)
        b3 = can_archive("archived", 10)
        b4 = can_archive("archived", 9)
        b5 = can_archive("published", 10)
        b6 = can_archive("published", 9)

        self.assertFalse(b1)
        self.assertFalse(b2)
        self.assertTrue(b3)
        self.assertTrue(b4)
        self.assertFalse(b5)
        self.assertTrue(b6)

    def test_can_archive_invalid_input(self):
        with self.assertRaisesMessage(ValueError, "views cannot be negative"):
            can_archive("draft", -1)
        with self.assertRaisesMessage(ValueError, "views cannot be negative"):
            can_archive("published", -1)
        with self.assertRaisesMessage(ValueError, "views cannot be negative"):
            can_archive("archived", -1)

        with self.assertRaisesMessage(ValueError, "invalid status"):
            can_archive("test", 10)

    def test_archive_post(self):
        p1 = BlogPost.objects.create(title="test", slug="new test", body="", status="published")
        p1.archive()

        p2 = BlogPost.objects.create(title="test", slug="new test2", body="")

        self.assertEqual(p1.status, BlogPost.ARCHIVED)
        self.assertFalse(p2.archive())

    def test_publish_post(self):
        p1 = BlogPost.objects.create(title="test", slug="new test", body="ahldask", status="published")

        p2 = BlogPost.objects.create(title="test", slug="valid_slug", body="a;jflkdl")

        self.assertFalse(p1.publish())
        self.assertTrue(p2.publish())

    def test_post_valid_input(self):
        p1 = BlogPost.objects.create(title="test", slug="new test", body="ahldask", status="published")
        
        self.assertEqual(p1.short_title(), "Test")
        self.assertEqual(p1.slug_value(), "test")
        self.assertEqual(p1.reading_time(), 1)
        self.assertEqual(p1.engagement_tier(), "new")
        self.assertTrue(p1.can_archive())