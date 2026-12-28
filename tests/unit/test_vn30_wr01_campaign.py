"""Exercise the registered-grant shape and actual native campaign evaluator."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools.maintenance.common import atomic_json, sha256_file
from tools.scoring import vn30_research_worker as worker


class CampaignTest(unittest.TestCase):
    def test_dynamic_sources_and_native_alternate(self):
        root = worker.ROOT
        prefix = root / 'outputs/vn30-rollout/acceptance'
        with TemporaryDirectory(dir=prefix) as folder, TemporaryDirectory() as scratch:
            home = Path(folder)

            def put(name, content):
                path = home / name
                atomic_json(path, content)
                return {'path': str(path.relative_to(root)), 'sha256': sha256_file(path)}

            context = {'request': {'ticker': 'MBB', 'referenceDate': '2026-11-30',
                                   'sector': 'BANK', 'universe': {}}}
            registered = worker.resolve_worker(worker.MODES[0], 'BANK')
            identity = {'ticker': 'MBB', 'cutoff': '2026-11-30', 'sector': 'BANK',
                        'universe': {}, 'mode': worker.MODES[0], 'methodology': worker.METHOD}
            grant = {'contract': worker.CAMPAIGN, 'status': 'OWNER_AUTHORIZED', 'identity': identity,
                     'worker': worker.digest(registered), 'implementation': worker.campaign_implementation(),
                     'methodologyPins': worker.methodology_pins(), 'ownerDirection': put('direction.json', {'fixture': True}),
                     'analyst': 'fixture Analyst', 'reviewer': 'fixture Reviewer', **worker.CAMPAIGN_POLICY}
            # Supply the prospective FR prerequisite from the real isolated coordinator.
            from runtime import run_financial_research
            from control import Universe
            universe = Universe('vn30-20260803-lifecycle-20261130')
            context['request']['universe'] = identity['universe'] = universe.pin
            raw = dict(ticker='MBB', referenceDate=identity['cutoff'], sector='BANK',
                       skill='equity-s1-s5-assessment', purpose='RETROSPECTIVE_RESEARCH')
            index = dict(ticker='MBB', sector='BANK', cutoff=identity['cutoff'], events=[
                dict(id='fy', kind='ANNUAL', audited=True, periodEnd='2025-12-31', publishedOn='2026-03-27',
                     source='fixture', qualified=True, dependencies=['earnings']),
                dict(id='interim', kind='INTERIM', periodEnd='2026-09-30', publishedOn='2026-10-30',
                     source='fixture', qualified=True, dependencies=['earnings'])])
            index_pin = put('index.json', index)
            subject = {**identity, 'securityId': universe.eligible('MBB', identity['cutoff'])['securityId']}
            bundle = put('bundle.json', dict(contract='vn30-fr-native-inputs-v1', identity=subject,
                         disclosureIndex=index_pin, indexHash=worker.digest(index), analyst='fixture', inputs={}))
            result = run_financial_research(raw, universe, scratch, native_bundle=bundle)
            grant['financialReporting'] = put('fr.json', dict(contract='vn30-fr-native-execution-v1',
                identity=identity, index=index_pin, trace=result['evidence'][0]['report'],
                authorizedOpenReasons=['FR_DATED_NATIVE_INPUT_UNBOUND']))
            pin = put('grant.json', grant)
            args = SimpleNamespace(mode=worker.MODES[0], authorization=pin['sha256'], reviewer=None,
                                   result_readback=False, analyst=home / 'input.json')
            real_read = worker.read

            def read(path):
                if path.name == 'RESEARCH_EXECUTION_AUTHORIZATIONS.json':
                    return {'contract': 'vn30-wr01-owner-authorizations-v1', 'grants': [pin]}
                return real_read(path)

            with patch.object(worker, 'read', side_effect=read):
                with self.assertRaisesRegex(ValueError, 'FR_EXECUTION_INCOMPLETE.*FR_DATED_NATIVE_INPUT_UNBOUND'):
                    worker.authorization(args, context, registered)
                with self.assertRaisesRegex(ValueError, 'RESEARCH_CAMPAIGN_AUTHORITY_SCOPE'):
                    worker.authorization(args, {'request': context['request'] | {'ticker': 'TCB'}}, registered)

            matrix = {r['rubric']: r for r in worker.read(worker.DIRECTORY / 'VN30_23_RUBRIC_ASSESSMENT_MATRIX.json')['rubrics']}
            registry = worker.read(worker.DIRECTORY / 'VN30_RESEARCH_METHODOLOGY_REGISTRY.json')
            metrics = put('financials.json', {'reported': 5, 'comparative': 10})
            evidence = {'ticker': 'MBB', 'cutoff': '2026-11-30', 'periodEnd': '2025-12-31',
                        'availableBy': '2026-03-31', 'scope': 'Fixture consolidated', 'unit': 'VND',
                        'sourcePolicy': 'Fixture audited statements', 'qualificationBasis': 'Fixture direct extraction',
                        'qualification': 'QUALIFIED_PUBLIC_RESEARCH', 'pin': metrics, 'locator': '/reported'}
            note = {'rationale': 'Fixture deterioration after comparable share reconciliation', 'refs': ['history']}
            assessment = {'id': 'GQ-HIST', 'normalization': 'BANK', 'scopeAligned': True,
                          'direct': {'proposal': None, 'evidence': {},
                                     'detailGap': 'NORMALIZED_ORGANIC_AND_PER_SHARE_BRIDGE_UNAVAILABLE', 'knownAdverse': False},
                          'profile': {'proposal': {'band': 'STRUCTURAL_VALUE_DESTRUCTIVE_CONTRACTION', 'points': 0,
                                                   'rationale': 'Fixture earnings halved', 'higher': 'No recovery',
                                                   'lower': 'No lower band'},
                                      'evidence': dict.fromkeys(('trend', 'base_effects', 'per_share', 'acquisitions',
                                                                 'persistent_deterioration'), note), 'reason': ''},
                          'counter': [note | {'effectOnBand': 'No material contradiction', 'disposition': 'BOUNDED_LIMITATION'}],
                          'limitations': ['Fixture'], 'assumptions': ['Comparable scope']}
            native = put('native.json', {'contract': 'vn30-wr01-native-input-v1', 'identity': identity,
                                         'author': grant['analyst'], 'rubric': 'GQ-HIST', 'assessment': assessment})
            packet = {'contract': 'vn30-wr01-campaign-rubric-v2', 'authorization': pin['sha256'],
                      'author': grant['analyst'], 'rubric': 'GQ-HIST', 'input': native,
                      'evidence': {'history': evidence}}
            for locator in ('/reported', '/comparative'):
                atomic_json(args.analyst, packet | {'evidence': {'history': evidence | {'locator': locator}}})
                result = worker.execute_campaign(args, pin, grant, context, matrix, registry, Path(scratch), None)
                self.assertEqual(result['receipt']['status'], 'NATIVE_PROPOSED_NUMERIC')
                self.assertEqual(result['receipt']['output']['points'], 0)
                self.assertIn('A_PROFILE', result['alternateRoutes']['GQ-HIST'])
                self.assertEqual(result['evidence']['history']['locator'], locator)
                self.assertEqual(result['scoreWrites'], 0)
            for bad in ({'locator': '/not-found'}, {'availableBy': '2026-12-01'}, {'ticker': 'TCB'}):
                with self.assertRaises(ValueError):
                    worker.campaign_evidence(grant, context, 'GQ-HIST', {'history': evidence | bad})
            args.reviewer = home / 'unsigned.json'
            with self.assertRaisesRegex(ValueError, 'CAMPAIGN_PROPOSAL_ONLY'):
                worker.execute_campaign(args, pin, grant, context, matrix, registry, Path(scratch), None)
