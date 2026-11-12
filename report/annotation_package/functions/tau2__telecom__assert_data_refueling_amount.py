# tau2/telecom/assert_data_refueling_amount
# .tau2-src-c3398666\src\tau2\domains\telecom\tools.py:724

    def assert_data_refueling_amount(
        self, customer_id: str, line_id: str, expected_amount: float
    ) -> bool:
        """
        Assert that the data refueling amount is as expected.
        """
        target_line = self._get_target_line(customer_id, line_id)
        return abs(target_line.data_refueling_gb - expected_amount) < 1e-6
