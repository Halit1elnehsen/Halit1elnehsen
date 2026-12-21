import datetime as dt
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from render_sections import streaks

class StreakTests(unittest.TestCase):
    def calendar(self,counts):
        start=dt.date(2026,12,1)
        return [{'date':str(start+dt.timedelta(days=i)),'contributionCount':count} for i,count in enumerate(counts)]

    def test_counts_days_not_contribution_volume(self):
        self.assertEqual(streaks(self.calendar([0,8,1,12])),(3,3))

    def test_today_can_be_empty_without_breaking_yesterday_streak(self):
        self.assertEqual(streaks(self.calendar([1,2,0])),(2,2))

    def test_older_longest_is_separate_from_current(self):
        self.assertEqual(streaks(self.calendar([1,1,1,1,0,1])),(1,4))

    def test_inactive_calendar(self):
        self.assertEqual(streaks(self.calendar([0,0,0])),(0,0))

if __name__=='__main__':unittest.main()
