import os
import unittest
from backend.database import (
    init_db, get_resources, get_resource_by_id, add_resource,
    record_download, toggle_bookmark, is_bookmarked, get_user_bookmarks,
    add_rating, add_comment, get_comments, get_community_posts,
    add_community_post, upvote_post, add_community_reply, add_report,
    get_reports, update_report_status, get_user_profile, update_user_profile,
    get_dashboard_metrics, get_platform_analytics
)
from backend.ai_engine import EduAIEngine
from backend.pdf_generator import generate_educational_pdf
from backend.text_extractor import extract_text_from_file

class TestEduShareAI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.ai = EduAIEngine()

    def test_database_initialization(self):
        resources = get_resources()
        self.assertGreaterEqual(len(resources), 5, "Database should have seeded resources")
        print(f"✅ DB Verification: {len(resources)} verified resources found.")

    def test_resource_fetching_and_filters(self):
        cs_res = get_resources(department="Computer Science & Engineering")
        self.assertGreaterEqual(len(cs_res), 1)
        
        pyqs = get_resources(doc_type="Question Paper")
        self.assertGreaterEqual(len(pyqs), 1)
        print("✅ Filter Verification: Department and Doc Type filters working.")

    def test_bookmark_lifecycle(self):
        user_id = 1
        res_id = 4
        # Toggle on
        status = toggle_bookmark(user_id, res_id, "Test Collection")
        self.assertTrue(is_bookmarked(user_id, res_id))
        
        # Verify in bookmarks list
        bms = get_user_bookmarks(user_id)
        bm_ids = [b['id'] for b in bms]
        self.assertIn(res_id, bm_ids)
        
        # Toggle off
        status_off = toggle_bookmark(user_id, res_id)
        self.assertFalse(status_off)
        print("✅ Bookmarking Lifecycle: Verified.")

    def test_download_recording(self):
        res = get_resources()[0]
        initial_downloads = res['downloads_count']
        record_download(user_id=1, resource_id=res['id'])
        
        updated_res = get_resource_by_id(res['id'])
        self.assertEqual(updated_res['downloads_count'], initial_downloads + 1)
        print("✅ Download Counter & History: Verified.")

    def test_ai_summarization_modes(self):
        sample_text = """
        Machine learning algorithms build a mathematical model based on training data in order to make predictions without being explicitly programmed.
        Supervised learning algorithms infer a mapping function from labeled data consisting of input-output pairs.
        Linear regression minimizes the Mean Squared Error (MSE) cost function J(theta) = 1/2m * sum((h(x) - y)^2).
        Gradient descent updates parameters iteratively via theta := theta - alpha * nabla J(theta).
        Backpropagation applies the multivariable chain rule to compute gradients across neural network layers.
        Regularization techniques like L1 Lasso and L2 Ridge prevent overfitting by penalizing large parameter weights.
        """
        # 1. Executive Summary
        exec_sum = self.ai.summarize_executive(sample_text)
        self.assertIn('summary', exec_sum)
        self.assertGreater(len(exec_sum['bullet_points']), 0)
        
        # 2. Detailed Breakdown
        detailed = self.ai.summarize_detailed(sample_text)
        self.assertGreater(len(detailed), 0)
        
        # 3. Key Topics
        topics = self.ai.extract_key_topics(sample_text)
        self.assertGreater(len(topics), 0)
        
        # 4. Cheatsheet
        cheatsheet = self.ai.generate_revision_cheatsheet(sample_text)
        self.assertIn('core_principles', cheatsheet)
        
        # 5. Definitions
        defs = self.ai.extract_definitions_and_formulas(sample_text)
        print("✅ AI Summariser: All 5 modes operational.")

    def test_ai_rag_qa(self):
        sample_docs = [{
            "id": 1,
            "title": "Machine Learning Foundations",
            "subject": "Machine Learning",
            "text": "Gradient descent is an iterative first-order optimization algorithm for finding a local minimum of a differentiable function. The step size is determined by the learning rate alpha."
        }]
        rag_res = self.ai.answer_question_with_rag("What determines the step size in gradient descent?", sample_docs)
        self.assertIn("answer", rag_res)
        self.assertGreater(len(rag_res["citations"]), 0)
        print(f"✅ AI RAG Assistant: Cited source '{rag_res['citations'][0]['doc_title']}' with confidence {rag_res['citations'][0]['confidence']:.1f}%.")

    def test_community_forum(self):
        pid = add_community_post(1, "Alex", "student", "Unit 3 Study Question", "What is LRU?", "Operating Systems", "#os")
        self.assertIsInstance(pid, int)
        upvote_post(pid)
        add_community_reply(pid, 2, "Prof. Elena", "LRU replaces the page that has not been used for the longest time.")
        
        posts = get_community_posts()
        target_post = next((p for p in posts if p['id'] == pid), None)
        self.assertIsNotNone(target_post)
        self.assertEqual(len(target_post['replies']), 1)
        print("✅ Community Forum & Replies: Verified.")

    def test_admin_analytics_and_reporting(self):
        analytics = get_platform_analytics()
        self.assertGreater(analytics['total_resources'], 0)
        
        add_report(resource_id=1, post_id=None, reported_by="Student123", reason="Test check")
        reports = get_reports()
        self.assertGreater(len(reports), 0)
        update_report_status(reports[0]['id'], 'resolved')
        print("✅ Admin Console & Moderation Queue: Verified.")

if __name__ == "__main__":
    unittest.main()

