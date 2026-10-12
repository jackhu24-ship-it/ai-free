# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'scripts')))

from multi_region_global_deployer import MultiRegionGlobalDeployer
from product_demand_forecaster import ProductDemandForecaster
from quickstart_install_starchain import install_and_verify_client


class TestMilestones176To180Suite(unittest.TestCase):
    def test_m176_multi_region_deployer(self):
        deployer = MultiRegionGlobalDeployer()
        res = deployer.execute_global_canary_rollout()
        self.assertEqual(res["status"], "GLOBAL_MULTI_REGION_DEPLOY_SUCCESS")
        self.assertEqual(len(res["active_regions"]), 3)
        self.assertEqual(res["total_global_pods"], 18)

    def test_m177_soc2_audit_doc_exists(self):
        doc_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'security', '20260906_SOC2_TYPE2_AND_FISMA_HIGH_AUDIT_REPORT.md'))
        self.assertTrue(os.path.exists(doc_path))

    def test_m178_demand_forecaster(self):
        forecaster = ProductDemandForecaster()
        cost = forecaster.generate_weekly_cost_breakdown()
        self.assertEqual(cost["status"], "BUDGET_UNDER_TARGET_PASS")
        self.assertEqual(cost["total_weekly_spend_usd"], 351.10)
        self.assertEqual(cost["cost_per_million_pqc_tx_usd"], 0.035)

    def test_m179_developer_api_and_quickstart(self):
        quick = install_and_verify_client("Test_Org")
        self.assertEqual(quick["status"], "QUICKSTART_INSTALL_SUCCESS")
        api_doc = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'api', 'DEVELOPER_API_AND_HELM_SDK_REFERENCE.md'))
        self.assertTrue(os.path.exists(api_doc))

    def test_m180_showcase_and_storyboard(self):
        sb_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'docs', 'marketing', '20260908_OFFICIAL_PRODUCT_SHOWCASE_AND_VIDEO_STORYBOARD.md'))
        self.assertTrue(os.path.exists(sb_path))
        portal_path = r"G:\我的雲端硬碟\AI產出成品總庫\00_🚀_一鍵工具站\20260908_Official_Showcase_Portal.html"
        self.assertTrue(os.path.exists(portal_path))


if __name__ == '__main__':
    unittest.main()
