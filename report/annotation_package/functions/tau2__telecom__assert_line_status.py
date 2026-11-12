# tau2/telecom/assert_line_status
# .tau2-src-c3398666\src\tau2\domains\telecom\tools.py:733

    def assert_line_status(
        self, customer_id: str, line_id: str, expected_status: LineStatus
    ) -> bool:
        """
        Assert that the line status is as expected.
        """
        target_line = self._get_target_line(customer_id, line_id)
        return target_line.status == expected_status
