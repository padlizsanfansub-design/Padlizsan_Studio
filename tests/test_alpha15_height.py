"""Magasságkorlát, sorrendtartó kiegyensúlyozás és mentett beállítások."""
import itertools
import random
import unittest
from PIL import Image
import studio_joiner as j
import test_alpha14_joiner as base_tests

# Nem örökítjük a TestCase osztályt: az alap tesztjei külön is futnak.
class HeightTests(unittest.TestCase):
    def setUp(self):
        fixture = base_tests.JoinerTest()
        fixture.setUp()
        self.fixture = fixture
        self.addCleanup(fixture.doCleanups)

    def plan(self, count=1, limit=20000):
        return self.fixture.plan(mode="max", max_outputs=count, max_height=limit)

    def make(self, heights, widths=None):
        for i, (w,h) in enumerate(zip(widths or [4]*len(heights), heights), 1):
            self.fixture.make(f"{i}.png", (w,h), (i,20,30))

    def sizes(self, job):
        return [self.read_size(p) for p in sorted(job.output.glob("*.png"))]

    @staticmethod
    def read_size(path):
        with Image.open(path) as image:
            return image.size

    def test_user_exact_example(self):
        self.make([16000,5000])
        plan=self.plan()
        self.assertEqual(list(map(len,plan.jobs[0].groups)), [1,1])
        result=self.fixture.run_plan(plan)
        self.assertEqual(result.outputs,2)
        self.assertEqual(self.sizes(plan.jobs[0]), [(4,16000),(4,5000)])
        self.assertTrue(any("1 helyett 2" in data[0] for kind,data in self.fixture.events if kind=="log"))

    def test_equal_limit_is_allowed(self):
        self.make([16000,4000])
        plan=self.plan()
        result=self.fixture.run_plan(plan)
        self.assertEqual(result.errors,[])
        self.assertEqual(list(map(len,plan.jobs[0].groups)), [2])
        self.assertEqual(self.sizes(plan.jobs[0]),[(4,20000)])
        self.fixture.make("3.png",(4,800))
        plan=self.plan()
        self.assertEqual(self.fixture.run_plan(plan).outputs,2)
        self.assertTrue(all(h<=20000 for _,h in self.sizes(plan.jobs[0])))

    def test_original_oversize_stays_separate(self):
        self.make([7000,25000,5000,7000])
        plan=self.plan()
        self.assertEqual(list(map(len,plan.jobs[0].groups)),[1,1,2])
        result=self.fixture.run_plan(plan)
        self.assertEqual(result.errors,[])
        self.assertEqual(self.sizes(plan.jobs[0]),[(4,7000),(4,25000),(4,12000)])
        self.assertTrue(any("2.png: önmagában 25 000 px" in data[0] for kind,data in self.fixture.events if kind=="log"))

    def test_mixed_width_causes_actual_height_overflow(self):
        self.make([8000,5000], [2,4])
        plan=self.plan()
        result=self.fixture.run_plan(plan)
        self.assertEqual(result.outputs,2)
        self.assertEqual(self.sizes(plan.jobs[0]), [(2,8000),(4,5000)])

    def test_mixed_width_exact_boundary(self):
        self.make([8000,4000],[2,4])
        plan=self.plan()
        self.assertEqual(self.fixture.run_plan(plan).outputs,1)
        self.assertEqual(self.sizes(plan.jobs[0]),[(4,20000)])

    def test_balance_not_equal_input_count(self):
        self.make([10000,10000,10000,1000,1000,1000,1000])
        plan=self.plan(count=3,limit=40000)
        self.assertEqual(list(map(len,plan.jobs[0].groups)),[1,1,5])
        self.assertEqual(self.fixture.run_plan(plan).outputs,3)
        self.assertEqual(self.sizes(plan.jobs[0]),[(4,10000),(4,10000),(4,14000)])

    def test_respect_requested_output_count_when_possible(self):
        self.make([100,100,100,100])
        plan=self.plan(count=3,limit=40000)
        self.assertEqual(len(plan.jobs[0].groups),3)
        self.assertEqual(self.fixture.run_plan(plan).outputs,3)

    def test_saved_height_and_other_modes_unaffected(self):
        self.make([16000,5000])
        settings=j.normalize_settings({"max_height":20000})
        self.assertEqual(settings["max_height"],20000)
        self.assertEqual(j.normalize_settings({})["max_height"],40000)
        self.assertEqual(j.normalize_settings({"max_height":0})["max_height"],1)
        for mode in ("fixed","ashura","four"):
            plan=self.fixture.plan(mode=mode,max_height=20000)
            self.assertEqual(self.fixture.run_plan(plan).outputs,1)
            self.assertEqual(self.sizes(plan.jobs[0]),[(4,21000)])

    def test_changed_limit_regenerates_and_skips_afterwards(self):
        self.make([16000,5000])
        old=self.plan(limit=40000); self.fixture.run_plan(old)
        new=self.plan(limit=20000)
        self.assertEqual(self.fixture.run_plan(new).outputs,2)
        self.assertEqual(len(self.fixture.run_plan(new).skipped),1)
        self.assertEqual(self.sizes(new.jobs[0]),[(4,16000),(4,5000)])

    def test_bad_image_does_not_stop_other_chapters(self):
        self.make([20])
        (self.fixture.chapter/"bad.png").write_bytes(b"bad")
        other=self.fixture.source/"Other"/"CH2";other.mkdir(parents=True)
        self.fixture.make("01.png",chapter=other)
        plan=self.plan()
        result=self.fixture.run_plan(plan)
        self.assertEqual(len(result.errors),1)
        self.assertEqual(len(result.good),1)

    def test_dimensions_changed_after_plan_does_not_write_over_limit(self):
        self.make([8000,5000])
        plan=self.plan()
        self.fixture.make("2.png",(4,15000))
        result=self.fixture.run_plan(plan)
        self.assertEqual(len(result.errors),1)
        self.assertFalse(plan.jobs[0].output.exists())

    def test_random_partitions_match_brute_force_optimum(self):
        rng=random.Random(15)
        def partitions(n):
            for mask in range(1 << (n-1)):
                cuts=[0]+[k+1 for k in range(n-1) if mask & (1<<k)]+[n]
                yield [(a,b) for a,b in zip(cuts,cuts[1:])]
        for _ in range(250):
            n=rng.randrange(1,9)
            dimensions=[(rng.randrange(1,9),rng.randrange(1,25)) for _ in range(n)]
            cap=rng.randrange(3,40)
            wanted=rng.randrange(1,n+1)
            valid=[]
            for partition in partitions(n):
                heights=[j.group_height(dimensions[a:b]) for a,b in partition]
                if all(h<=cap or (b-a==1 and dimensions[a][1]>cap)
                       for (a,b),h in zip(partition,heights)):
                    valid.append((len(partition),max((h for (a,b),h in zip(partition,heights) if dimensions[a][1]<=cap),default=0)))
            target=max(wanted,min(x[0] for x in valid))
            optimal=min(x[1] for x in valid if x[0]==target)
            groups=j.partition_max_outputs(list(range(n)),dimensions,wanted,cap)
            self.assertEqual(list(itertools.chain.from_iterable(groups)),list(range(n)))
            self.assertEqual(len(groups),target)
            for group in groups:
                height=j.group_height([dimensions[k] for k in group])
                self.assertTrue(height<=cap or (len(group)==1 and height==dimensions[group[0]][1]>cap))
            actual=max((j.group_height([dimensions[k] for k in group]) for group in groups if dimensions[group[0]][1]<=cap),default=0)
            self.assertEqual(actual,optimal,(dimensions,wanted,cap,groups))

if __name__=="__main__":
    unittest.main()
