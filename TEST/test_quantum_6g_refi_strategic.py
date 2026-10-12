# -*- coding: utf-8 -*-
import unittest, sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
from quantum_6g_refi_strategic_core import QuantumAiFleetGridOptimizer, StarlightApacCorridorDeployer, GlobalReFiComplianceAutomationHub

class TestQuantum6GReFiStrategic(unittest.TestCase):
    def test_01_phase_a_qaoa_quantum_fleet(self):
        optimizer = QuantumAiFleetGridOptimizer(qbits=128, p_layers=4)
        res = optimizer.optimize_traffic_grid_qaoa(fleet_size=50000, congestion_index=0.85)
        self.assertEqual(res['status'], 'GLOBAL_OPTIMUM_CONVERGED')
        self.assertEqual(res['qbits_allocated'], 128)
        self.assertTrue(res['convergence_fidelity'] > 0.98)
        self.assertTrue(res['latency_reduction_pct'] >= 40.0)
        self.assertTrue(res['fleet_energy_gain_pct'] > 20.0)

    def test_02_phase_b_starlight_apac_trial(self):
        deployer = StarlightApacCorridorDeployer()
        for city in ['Taipei_Xinyi', 'Tokyo_Marunouchi', 'Singapore_MarinaBay']:
            rep = deployer.execute_apac_corridor_field_trial(city)
            self.assertEqual(rep['status'], 'APAC_TRIAL_CERTIFIED')
            self.assertTrue(rep['distance_m'] >= 1000)
            self.assertTrue(rep['measured_throughput_gbps'] >= 100.0)
            self.assertEqual(rep['holographic_8k_stream'], 'ZERO_FRAME_DROP_PASS')
            self.assertTrue(rep['beam_tracking_latency_ns'] < 15.0)

    def test_03_phase_c_refi_compliance_defi(self):
        hub = GlobalReFiComplianceAutomationHub()
        res = hub.sync_and_settle_carbon_defi('Verra_VCS', fleet_trips=100000, co2_tons=265.0)
        self.assertEqual(res['status'], 'GLOBAL_REFI_SETTLED')
        self.assertEqual(res['registry_standard'], 'Verra_VCS')
        self.assertEqual(res['certified_co2_tons'], 265.0)
        self.assertEqual(res['settlement_amount_usd'], 6492.50)
        self.assertTrue(res['compliance_proof_hash'].startswith('0x'))

if __name__ == '__main__':
    unittest.main()
