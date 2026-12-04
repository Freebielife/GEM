import unittest
from trades import swap_rows, PRIMARY, USDT, MASTER_RAW


class StableQuoteTests(unittest.TestCase):
    def event(self, source, target, amount_in, amount_out, status='ok'):
        return {'in_progress': False, 'timestamp': 123, 'lt': '1', 'actions': [{
            'type': 'JettonSwap', 'status': status, 'base_transactions': ['a'*64],
            'JettonSwap': {'dex': 'stonfi', 'jetton_master_in': {'address': source},
                           'jetton_master_out': {'address': target}, 'amount_in': amount_in,
                           'amount_out': amount_out, 'user_wallet': {'address': '0:'+'b'*64}}}]}

    def test_usdt_decimals_and_direction(self):
        event = self.event(USDT, MASTER_RAW, '8552994', '31673820864790')
        row, = swap_rows(event, PRIMARY)
        self.assertEqual(row['kind'], 'buy')
        self.assertEqual(row['quoteAmount'], '8.552994')
        self.assertEqual(row['tokenAmount'], '31673.82086479')
        self.assertNotIn('ton', row)
        row, = swap_rows(self.event(MASTER_RAW, USDT, '31673820864790', '8552994'), PRIMARY)
        self.assertEqual(row['kind'], 'sell')

    def test_reject_failed_or_unrelated_assets(self):
        self.assertEqual(list(swap_rows(self.event(USDT, MASTER_RAW, '1', '1', 'failed'), PRIMARY)), [])
        self.assertEqual(list(swap_rows(self.event('0:'+'c'*64, MASTER_RAW, '1', '1'), PRIMARY)), [])
