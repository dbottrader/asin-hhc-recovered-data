# Fixing the Fourier Model Comparison

- context_uuid: 7d9c09d1-f347-4527-9203-c0cfac370923
- created_at: 2026-09-09T04:46:09.310844Z
- updated_at: 2026-09-09T05:25:33.386158Z
- mode: ASI
- collection_uuid: 
- entries: 4

## 2026-09-09T04:46:09.328281Z (asi)

### Query

This is useful. The pasted material gives us the actual 360-point radial datasets that the calibration engine consumed, so we can inspect what was really being fitted rather than just trusting the rendered figure.

What jumps out

The two datasets are unmistakably 18-fold synthetic constructions.

For the first dataset, the large-radius maxima occur approximately every 20°:

15°, 33°, 55°, 73°, 95°, 113°, ...

and the second dataset likewise has maxima approximately every 20°, but with the phase shifted.

That corresponds to:

\[
360°/18 = 20°
\]

So the engine's recovery of:

m ≈ 18

is exactly what we'd expect from these inputs.

The fitted parameters are internally excellent

Parameter	2023	2026	Change

m	17.99978	17.99986	~0
n1	1.9799	2.1542	+0.1743
n2	9.9157	7.3564	−2.5593
n3	9.9252	12.8628	+2.9376
rotation	~0°	4.0003°	+4°
invariant scale	99.879	100.093	+0.214%


That last number is particularly clean. After accounting for the a/scale degeneracy, the two synthetic formations have essentially identical normalized scale.

And the model separation is enormous

For 2023:

Superformula BIC = 269.42

versus approximately:

Null/Fourier BIC = 3289.20

ΔBIC ≈ 3019.79

For 2026:

Superformula BIC = 299.97

versus:

Null/Fourier BIC = 3136.22

ΔBIC ≈ 2836.25

So the engine is absolutely capable of recognizing the synthetic superformula signal.

But there is an important wrinkle I would fix before touching the real aerial data:

The Fourier comparison isn't really a Fourier competitor yet

Both Fourier entries say:

"nHarmonics": 0

That makes the Fourier model effectively the same radial-mean/null model. So the reported competition is really:

superformula vs null-like baseline

rather than a genuine Fourier-vs-superformula contest.

That's not fatal for calibration, but I'd change the engine so the Fourier model actually evaluates a prescribed harmonic range, for example N=1...12, and then selects its BIC-optimal harmonic count. Otherwise we are giving the Fourier family an artificially neutered opponent.

Most important: we now have the control geometry

This means we should not generate another synthetic dataset.

The next experiment should use the actual geometry preserved in the Library, with the synthetic datasets retained permanently as the calibration/control set.

The clean architecture becomes:

CONTROL

synthetic 2023 → engine → expected m≈18

synthetic 2026 → engine → expected m≈18

↓

TEST

actual aerial 2023 → identical engine

actual aerial 2026 → identical engine

↓

blind comparison

m / n1 / n2 / n3 / rotation / invariant scale / BIC

That is much stronger than simply rerunning the same construction.

And there's one especially interesting thing in the data you pasted: the 2023 and 2026 invariant scales converge to ~100 despite their raw fitted scales being 244.18 and 100.97. That's exactly why the degeneracy correction needs to remain in the engine rather than comparing raw scale.

So the calibration itself looks coherent. Now we need to crack open that Geometry Preservation ZIP and see whether these 360-point arrays are actually present there, or whether the real aerial geometry exists in another representation.{
  "superformula_2023": {
    "m": 17.999776720157616,
    "n1": 1.9799145019650353,
    "n2": 9.915687853550688,
    "n3": 9.92515996684491,
    "a": 0.8365251951772883,
    "b": 0.8365251951772883,
    "rot": -1.890593767490635e-05,
    "scale": 244.18003652378673,
    "rss": 667.5937573083644,
    "bic": 269.4161236167643
  },
  "superformula_2026": {
    "m": 17.99985616423998,
    "n1": 2.1541635476863816,
    "n2": 7.356370994408797,
    "n3": 12.862752420784064,
    "a": 0.9974450715261091,
    "b": 0.9974450715261091,
    "rot": 0.06980001294509659,
    "scale": 100.97129969018675,
    "rss": 726.7321861855866,
    "bic": 299.9722708389163
  },
  "delta_2026_minus_2023": {
    "n1": 0.17424904572134636,
    "n2": -2.559316859141891,
    "n3": 2.9375924539391534,
    "scale": -143.20873683359997,
    "rot_deg": 4.000329382149056,
    "m": 7.944408236326694e-05
  },
  "morph_axis": "n2 decreases, n3 increases, rot increases: lobes sharpen and rotate",
  "normalization_note": "Superformula scale-a degeneracy: fit absorbs overall size into scale vs a=b. Compare formations via invariant scale*a^(n2/n1) with a=b=1 normalization.",
  "invariant_scale": {
    "roundway_2023": 99.87902835564445,
    "roundway_2026": 100.09304316453196
  }
}formation,model,rss,bic,delta_bic_vs_best,params
roundway_2023,superformula,6.675938e+02,269.42,0.00,"{""m"": 17.999776720157616, ""n1"": 1.9799145019650353, ""n2"": 9.915687853550688, ""n3"": 9.92515996684491, ""a"": 0.8365251951772883, ""b"": 0.8365251951772883, ""rot"": -1.890593767490635e-05, ""scale"": 244.18003652378673}"
roundway_2023,fourier,3.236732e+06,3289.20,3019.79,"{""nHarmonics"": 0}"
roundway_2023,golden,3.236731e+06,3295.09,3025.67,"{""angle"": 137.507764, ""amplitude"": -0.07349598855795515}"
roundway_2023,null,3.236732e+06,3289.20,3019.79,"{""r0"": 188.84703222222223}"
roundway_2026,superformula,7.267322e+02,299.97,0.00,"{""m"": 17.99985616423998, ""n1"": 2.1541635476863816, ""n2"": 7.356370994408797, ""n3"": 12.862752420784064, ""a"": 0.9974450715261091, ""b"": 0.9974450715261091, ""rot"": 0.06980001294509659, ""scale"": 100.97129969018675}"
roundway_2026,fourier,2.116188e+06,3136.22,2836.25,"{""nHarmonics"": 0}"
roundway_2026,golden,2.116188e+06,3142.11,2842.13,"{""angle"": 137.507764, ""amplitude"": -0.028981995322215605}"
roundway_2026,null,2.116188e+06,3136.22,2836.25,"{""r0"": 173.43640194444444}"
{
  "source_hash": "9e83700d8a075ad7e9cfc87ea7386755ad2509292441560291bc046e50e894bf",
  "timestamp": "2026-09-08T12:33:00-05:00",
  "data_points": 360,
  "models": {
    "superformula": {
      "m": 17.99985616423998,
      "n1": 2.1541635476863816,
      "n2": 7.356370994408797,
      "n3": 12.862752420784064,
      "a": 0.9974450715261091,
      "b": 0.9974450715261091,
      "rot": 0.06980001294509659,
      "scale": 100.97129969018675,
      "rss": 726.7321861855866,
      "bic": 299.9722708389163
    },
    "fourier": {
      "nHarmonics": 0,
      "rss": 2116188.20159379,
      "bic": 3136.2204803974664
    },
    "golden": {
      "angle": 137.507764,
      "amplitude": -0.028981995322215605,
      "rss": 2116188.0504016993,
      "bic": 3142.106558708541
    },
    "null": {
      "r0": 173.43640194444444,
      "rss": 2116188.2015937883,
      "bic": 3136.220480397466
    }
  },
  "best_model": "superformula",
  "governance": {
    "hold": true,
    "reason": "NO RECEIPT = NO PROMOTION until physical replication"
  },
  "code_version": "CP8_Measurement_Engine_v1",
  "provenance": "SIMULATED construction-derived parameters; replace with measured aerial geometry before any promotion",
  "morph_calibration": {
    "stages": [
      {
        "stage": 1,
        "n2": 9.915687853550688,
        "n3": 9.92515996684491,
        "rot_deg": -0.0010832304365095105
      },
      {
        "stage": 2,
        "n2": 9.68302268453779,
        "n3": 10.192213826293925,
        "rot_deg": 0.36258307703158654
      },
      {
        "stage": 3,
        "n2": 9.450357515524889,
        "n3": 10.459267685742939,
        "rot_deg": 0.7262493844996826
      },
      {
        "stage": 4,
        "n2": 9.21769234651199,
        "n3": 10.726321545191952,
        "rot_deg": 1.0899156919677784
      },
      {
        "stage": 5,
        "n2": 8.985027177499092,
        "n3": 10.993375404640966,
        "rot_deg": 1.4535819994358745
      },
      {
        "stage": 6,
        "n2": 8.752362008486193,
        "n3": 11.26042926408998,
        "rot_deg": 1.8172483069039707
      },
      {
        "stage": 7,
        "n2": 8.519696839473292,
        "n3": 11.527483123538994,
        "rot_deg": 2.1809146143720666
      },
      {
        "stage": 8,
        "n2": 8.287031670460394,
        "n3": 11.794536982988008,
        "rot_deg": 2.5445809218401627
      },
      {
        "stage": 9,
        "n2": 8.054366501447495,
        "n3": 12.061590842437022,
        "rot_deg": 2.908247229308259
      },
      {
        "stage": 10,
        "n2": 7.821701332434595,
        "n3": 12.328644701886036,
        "rot_deg": 3.271913536776355
      },
      {
        "stage": 11,
        "n2": 7.589036163421696,
        "n3": 12.59569856133505,
        "rot_deg": 3.635579844244451
      },
      {
        "stage": 12,
        "n2": 7.356370994408797,
        "n3": 12.862752420784064,
        "rot_deg": 3.999246151712547
      }
    ]
  }
}{
  "source_hash": "344b53bfc289d45be7001a485b87ab59b1298142634cbbec2fa0aa1d83170482",
  "timestamp": "2026-09-08T12:33:00-05:00",
  "data_points": 360,
  "models": {
    "superformula": {
      "m": 17.999776720157616,
      "n1": 1.9799145019650353,
      "n2": 9.915687853550688,
      "n3": 9.92515996684491,
      "a": 0.8365251951772883,
      "b": 0.8365251951772883,
      "rot": -1.890593767490635e-05,
      "scale": 244.18003652378673,
      "rss": 667.5937573083644,
      "bic": 269.4161236167643
    },
    "fourier": {
      "nHarmonics": 0,
      "rss": 3236731.766401686,
      "bic": 3289.2016359970366
    },
    "golden": {
      "angle": 137.507764,
      "amplitude": -0.07349598855795515,
      "rss": 3236730.794102826,
      "bic": 3295.0876318861797
    },
    "null": {
      "r0": 188.84703222222223,
      "rss": 3236731.7664016862,
      "bic": 3289.2016359970366
    }
  },
  "best_model": "superformula",
  "governance": {
    "hold": true,
    "reason": "NO RECEIPT = NO PROMOTION until physical replication"
  },
  "code_version": "CP8_Measurement_Engine_v1",
  "provenance": "SIMULATED construction-derived parameters; replace with measured aerial geometry before any promotion",
  "morph_calibration": {
    "stages": [
      {
        "stage": 1,
        "n2": 9.915687853550688,
        "n3": 9.92515996684491,
        "rot_deg": -0.0010832304365095105
      },
      {
        "stage": 2,
        "n2": 9.68302268453779,
        "n3": 10.192213826293925,
        "rot_deg": 0.36258307703158654
      },
      {
        "stage": 3,
        "n2": 9.450357515524889,
        "n3": 10.459267685742939,
        "rot_deg": 0.7262493844996826
      },
      {
        "stage": 4,
        "n2": 9.21769234651199,
        "n3": 10.726321545191952,
        "rot_deg": 1.0899156919677784
      },
      {
        "stage": 5,
        "n2": 8.985027177499092,
        "n3": 10.993375404640966,
        "rot_deg": 1.4535819994358745
      },
      {
        "stage": 6,
        "n2": 8.752362008486193,
        "n3": 11.26042926408998,
        "rot_deg": 1.8172483069039707
      },
      {
        "stage": 7,
        "n2": 8.519696839473292,
        "n3": 11.527483123538994,
        "rot_deg": 2.1809146143720666
      },
      {
        "stage": 8,
        "n2": 8.287031670460394,
        "n3": 11.794536982988008,
        "rot_deg": 2.5445809218401627
      },
      {
        "stage": 9,
        "n2": 8.054366501447495,
        "n3": 12.061590842437022,
        "rot_deg": 2.908247229308259
      },
      {
        "stage": 10,
        "n2": 7.821701332434595,
        "n3": 12.328644701886036,
        "rot_deg": 3.271913536776355
      },
      {
        "stage": 11,
        "n2": 7.589036163421696,
        "n3": 12.59569856133505,
        "rot_deg": 3.635579844244451
      },
      {
        "stage": 12,
        "n2": 7.356370994408797,
        "n3": 12.862752420784064,
        "rot_deg": 3.999246151712547
      }
    ]
  }
}theta_deg, radius_px
0, 118.7092
1, 112.0626
2, 106.1507
3, 100.2926
4, 99.5530
5, 100.2670
6, 105.1682
7, 109.9389
8, 119.7782
9, 128.2133
10, 150.5485
11, 171.9965
12, 206.5225
13, 250.9689
14, 305.4593
15, 340.7739
16, 312.6099
17, 249.3931
18, 196.4700
19, 160.5326
20, 133.1951
21, 115.7332
22, 108.1872
23, 100.8353
24, 97.1195
25, 100.6201
26, 106.8934
27, 116.2149
28, 132.2619
29, 159.5590
30, 198.0450
31, 249.3472
32, 310.2577
33, 340.6567
34, 307.1038
35, 250.7238
36, 206.3189
37, 173.7054
38, 147.8882
39, 129.7640
40, 119.1793
41, 110.3943
42, 105.9619
43, 99.1312
44, 99.0076
45, 99.8008
46, 101.7126
47, 110.2126
48, 119.4496
49, 129.8761
50, 150.2771
51, 173.3740
52, 206.4430
53, 251.7763
54, 307.4615
55, 338.0812
56, 312.2940
57, 250.6011
58, 194.0476
59, 160.0246
60, 134.1249
61, 119.1770
62, 106.9362
63, 101.8138
64, 100.5143
65, 100.5267
66, 108.4927
67, 117.8473
68, 135.2393
69, 158.7213
70, 198.3284
71, 250.6047
72, 311.1061
73, 341.0271
74, 307.9176
75, 253.8606
76, 203.1416
77, 173.4658
78, 148.8963
79, 130.8435
80, 117.1479
81, 111.9088
82, 102.4210
83, 101.9085
84, 101.9528
85, 98.6586
86, 103.8599
87, 108.0592
88, 119.0240
89, 133.2558
90, 151.2340
91, 169.4739
92, 204.6395
93, 252.2291
94, 308.3970
95, 340.7110
96, 310.2539
97, 250.1426
98, 196.6742
99, 159.1984
100, 133.3989
101, 118.5856
102, 108.0566
103, 101.7017
104, 99.6675
105, 99.9138
106, 106.8655
107, 119.8144
108, 134.2147
109, 157.3445
110, 198.7008
111, 250.4923
112, 314.5353
113, 340.1730
114, 305.3359
115, 249.0023
116, 207.4877
117, 175.9954
118, 146.9673
119, 130.0136
120, 119.5522
121, 108.7775
122, 103.9078
123, 100.5333
124, 100.2879
125, 102.7003
126, 104.3468
127, 111.4014
128, 118.0280
129, 131.4759
130, 144.9913
131, 169.9662
132, 206.6958
133, 250.2886
134, 306.8978
135, 340.8927
136, 313.3566
137, 250.9147
138, 198.2246
139, 159.3365
140, 133.4531
141, 116.9074
142, 106.8627
143, 100.1464
144, 99.1788
145, 101.7023
146, 107.9722
147, 117.4964
148, 131.6150
149, 159.3956
150, 197.0372
151, 251.3237
152, 312.2399
153, 339.1139
154, 304.9423
155, 254.1897
156, 206.6369
157, 174.8883
158, 151.3928
159, 129.7571
160, 119.2358
161, 110.7102
162, 105.1531
163, 101.8709
164, 100.3031
165, 101.3193
166, 102.0599
167, 109.7749
168, 117.5364
169, 131.1734
170, 147.4973
171, 173.0689
172, 206.7305
173, 251.6368
174, 306.5022
175, 340.2186
176, 310.7014
177, 249.4502
178, 195.9557
179, 160.0860
180, 134.5217
181, 118.8767
182, 105.6018
183, 103.1728
184, 98.8560
185, 100.7397
186, 107.2986
187, 117.1597
188, 134.9373
189, 158.6428
190, 195.0949
191, 248.4282
192, 313.3411
193, 340.1456
194, 304.2767
195, 251.1864
196, 203.1680
197, 174.8255
198, 145.9119
199, 131.7024
200, 119.4733
201, 107.8480
202, 104.7641
203, 102.5538
204, 100.7014
205, 101.4496
206, 105.7373
207, 110.2644
208, 119.1625
209, 130.7942
210, 149.1464
211, 170.7290
212, 206.6896
213, 250.4158
214, 304.3920
215, 340.6271
216, 313.9126
217, 251.1395
218, 195.9257
219, 160.5511
220, 133.8193
221, 117.8187
222, 107.7291
223, 98.3653
224, 100.2874
225, 100.2967
226, 106.5487
227, 115.7932
228, 132.2257
229, 158.0891
230, 197.9375
231, 252.1960
232, 311.3353
233, 341.7169
234, 305.6320
235, 248.3058
236, 205.7268
237, 172.8096
238, 147.5557
239, 131.4376
240, 119.5167
241, 108.7279
242, 102.0984
243, 100.7262
244, 99.6834
245, 100.5291
246, 105.7945
247, 112.6114
248, 118.0329
249, 132.0326
250, 149.6101
251, 173.2109
252, 207.0732
253, 250.5899
254, 307.1377
255, 343.1159
256, 312.5786
257, 248.7671
258, 197.6107
259, 161.3976
260, 135.0540
261, 117.1596
262, 109.9094
263, 99.9665
264, 100.7551
265, 101.8169
266, 105.8043
267, 119.8339
268, 135.0224
269, 157.7538
270, 197.6017
271, 249.0495
272, 308.5189
273, 339.0459
274, 306.4233
275, 252.1273
276, 205.7503
277, 172.2089
278, 148.9037
279, 130.6678
280, 120.4233
281, 110.2460
282, 104.7545
283, 101.8693
284, 98.4142
285, 99.9943
286, 106.6065
287, 110.5260
288, 118.2339
289, 131.4965
290, 147.4762
291, 172.5590
292, 204.5031
293, 251.5878
294, 303.6614
295, 342.0756
296, 310.6037
297, 247.3251
298, 196.3634
299, 158.9475
300, 134.7292
301, 116.2869
302, 108.1910
303, 107.2765
304, 98.0820
305, 102.3477
306, 107.1287
307, 118.2937
308, 131.7829
309, 157.7775
310, 197.3886
311, 249.6393
312, 313.8260
313, 339.0220
314, 306.2897
315, 255.5435
316, 204.3536
317, 170.7854
318, 148.1460
319, 130.9174
320, 119.9241
321, 110.2174
322, 103.1785
323, 101.3752
324, 103.9579
325, 102.9658
326, 100.1404
327, 109.8100
328, 117.3452
329, 131.9176
330, 147.9388
331, 175.0402
332, 206.8988
333, 252.5094
334, 306.3078
335, 340.0188
336, 311.8834
337, 251.6399
338, 197.5007
339, 158.9773
340, 136.4132
341, 118.2929
342, 107.4783
343, 100.6541
344, 99.1510
345, 100.8871
346, 103.4062
347, 119.5300
348, 135.3503
349, 159.1826
350, 198.2681
351, 250.3539
352, 311.9305
353, 336.3671
354, 305.6784
355, 251.9721
356, 207.9165
357, 174.9016
358, 150.3374
359, 129.2418theta_deg, radius_px
0, 100.0018
1, 102.0038
2, 105.9787
3, 113.7024
4, 127.8365
5, 147.0688
6, 178.0573
7, 223.0934
8, 282.0685
9, 357.1681
10, 400.7348
11, 358.6341
12, 282.9649
13, 219.6874
14, 177.9232
15, 149.5992
16, 126.5021
17, 114.3518
18, 103.5381
19, 99.6214
20, 97.2374
21, 101.2031
22, 104.4887
23, 115.4452
24, 128.7536
25, 148.2759
26, 174.1919
27, 220.2750
28, 282.7340
29, 358.2688
30, 397.7048
31, 357.3822
32, 281.3390
33, 219.8698
34, 179.5584
35, 147.3450
36, 128.4697
37, 116.3648
38, 105.5145
39, 101.3881
40, 100.1657
41, 101.6514
42, 104.5523
43, 115.1525
44, 130.5567
45, 146.2356
46, 179.2561
47, 221.2621
48, 281.8446
49, 361.0994
50, 401.1434
51, 356.2999
52, 282.9186
53, 221.9481
54, 177.6839
55, 149.5806
56, 128.4187
57, 116.0391
58, 108.5477
59, 100.5422
60, 100.3047
61, 100.8607
62, 106.5808
63, 113.2575
64, 127.6495
65, 148.2620
66, 179.3152
67, 222.8009
68, 280.8215
69, 356.9068
70, 400.9704
71, 355.1102
72, 282.1120
73, 220.9371
74, 179.8526
75, 149.5904
76, 128.0276
77, 114.4854
78, 106.0146
79, 103.8410
80, 99.3580
81, 101.1002
82, 106.9188
83, 114.8571
84, 128.2225
85, 146.8852
86, 177.9498
87, 220.4177
88, 284.5560
89, 359.0784
90, 399.9638
91, 359.1014
92, 282.2970
93, 222.6613
94, 177.9590
95, 149.4313
96, 126.5821
97, 115.5583
98, 103.8576
99, 98.5027
100, 99.5433
101, 100.2058
102, 106.6360
103, 118.4054
104, 127.2709
105, 147.6204
106, 178.2752
107, 221.8226
108, 282.5422
109, 357.7899
110, 401.0537
111, 358.8787
112, 281.2563
113, 220.9643
114, 178.0200
115, 146.9745
116, 128.9082
117, 113.7513
118, 107.8480
119, 101.8448
120, 100.1340
121, 100.6691
122, 106.2120
123, 112.0416
124, 126.8214
125, 149.1005
126, 174.7742
127, 222.3530
128, 280.1876
129, 359.2339
130, 398.7318
131, 359.2673
132, 283.0032
133, 218.7778
134, 179.8408
135, 150.7188
136, 128.4198
137, 114.6274
138, 106.1501
139, 100.0930
140, 101.6479
141, 100.7414
142, 106.3131
143, 113.8483
144, 127.5794
145, 146.6397
146, 179.8527
147, 220.8519
148, 284.2557
149, 358.1188
150, 398.9584
151, 357.6088
152, 281.9664
153, 221.0950
154, 177.4042
155, 148.1064
156, 126.4506
157, 113.8280
158, 108.8710
159, 100.5488
160, 98.4189
161, 102.0617
162, 108.5008
163, 112.8572
164, 128.2057
165, 147.6082
166, 175.3255
167, 222.1855
168, 282.7716
169, 358.2060
170, 398.8715
171, 358.7810
172, 281.9978
173, 220.8687
174, 176.3047
175, 146.7321
176, 130.5218
177, 114.2776
178, 106.8274
179, 101.5050
180, 99.3383
181, 100.7937
182, 107.3350
183, 114.5855
184, 128.2913
185, 148.5896
186, 179.7318
187, 222.1038
188, 283.3807
189, 357.2534
190, 397.9270
191, 359.5231
192, 284.2565
193, 220.8720
194, 178.7799
195, 149.7284
196, 129.7652
197, 116.4203
198, 105.7065
199, 103.8282
200, 98.1301
201, 102.8483
202, 107.1308
203, 116.3487
204, 131.3370
205, 150.7829
206, 176.2493
207, 218.5501
208, 284.0321
209, 356.5763
210, 399.9814
211, 359.3584
212, 280.3411
213, 217.9181
214, 178.3560
215, 148.6228
216, 128.1498
217, 115.0961
218, 105.0991
219, 99.2854
220, 99.7500
221, 100.0981
222, 103.9247
223, 115.7968
224, 128.4264
225, 149.1661
226, 176.4831
227, 220.0960
228, 281.3082
229, 356.7688
230, 400.2931
231, 356.9243
232, 283.3409
233, 221.5927
234, 181.0048
235, 146.4671
236, 129.8503
237, 114.9040
238, 106.3688
239, 99.3809
240, 99.3097
241, 102.6705
242, 106.2662
243, 115.1598
244, 128.0824
245, 150.2881
246, 177.9349
247, 217.7824
248, 281.7687
249, 355.1456
250, 395.1228
251, 357.3036
252, 284.8071
253, 221.1537
254, 176.2082
255, 147.1452
256, 130.2144
257, 115.2747
258, 106.4619
259, 101.4755
260, 100.0576
261, 102.7638
262, 107.2187
263, 115.3618
264, 126.9542
265, 149.3229
266, 176.9407
267, 222.7238
268, 280.9002
269, 357.8924
270, 399.9890
271, 356.1118
272, 285.3897
273, 223.2737
274, 177.2717
275, 149.7139
276, 129.0865
277, 111.1179
278, 106.7655
279, 101.4637
280, 100.1248
281, 99.9404
282, 105.9859
283, 114.7709
284, 130.3006
285, 149.0579
286, 177.9587
287, 223.3765
288, 281.9739
289, 357.5146
290, 397.2749
291, 360.4525
292, 284.2533
293, 222.4583
294, 178.9704
295, 148.7215
296, 128.8417
297, 114.6602
298, 106.0845
299, 101.6371
300, 102.2677
301, 102.3892
302, 106.3022
303, 114.1692
304, 127.5660
305, 150.9603
306, 178.7271
307, 221.1844
308, 282.2875
309, 356.4352
310, 399.8997
311, 359.4093
312, 282.2180
313, 220.7422
314, 177.6355
315, 148.7207
316, 126.1289
317, 114.6852
318, 105.1083
319, 102.8826
320, 98.8441
321, 102.4213
322, 108.6765
323, 114.5679
324, 127.6161
325, 148.8434
326, 177.9640
327, 219.5926
328, 283.4982
329, 361.1221
330, 399.6128
331, 357.7945
332, 281.2394
333, 221.5617
334, 176.0966
335, 146.8959
336, 130.4380
337, 113.6801
338, 108.0119
339, 103.8422
340, 100.3890
341, 102.3858
342, 109.3183
343, 114.7432
344, 127.6290
345, 146.5264
346, 178.0296
347, 223.3018
348, 284.2462
349, 356.6857
350, 398.7169
351, 357.3425
352, 283.2452
353, 220.7751
354, 178.2887
355, 149.0014
356, 128.0703
357, 114.9780
358, 106.6998
359, 101.4297<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CP8 Measurement Engine v1</title>
<style>
  body { background: #0a0f10; color: #c7d1d0; font-family: 'Courier New', monospace; padding: 20px; }
  .container { max-width: 1200px; margin: 0 auto; background: #0c1213; border: 1px solid #1a2a2e; padding: 20px; border-radius: 8px; }
  h1, h2, h3 { color: #00e5c0; letter-spacing: 0.1em; }
  .badge { display: inline-block; padding: 2px 10px; border-radius: 3px; font-size: 10px; background: #1a0a0a; color: #ff4d4d; border: 1px solid #3a0f0f; margin-left: 10px; }
  .section { border-top: 1px solid #1a2a2e; padding-top: 15px; margin-top: 15px; }
  table { width: 100%; border-collapse: collapse; font-size: 11px; }
  th, td { padding: 6px 8px; border-bottom: 1px solid #1a2a2e; text-align: left; }
  th { color: #6a8a87; }
  .highlight { color: #00e5c0; }
  textarea { width: 100%; background: #050809; border: 1px solid #1e3533; color: #a8c4c1; padding: 10px; font-family: monospace; font-size: 11px; border-radius: 4px; box-sizing: border-box; }
  button { background: #0a1e1c; border: 1px solid #00e5c0; color: #00e5c0; padding: 6px 20px; border-radius: 4px; cursor: pointer; font-family: inherit; }
  button:hover { background: #00e5c0; color: #0a0f10; }
  .grid-overlay { display: grid; grid-template-columns: repeat(234, 1fr); gap: 1px; background: #1a2a2e; height: 60px; overflow: hidden; margin: 10px 0; }
  .grid-cell { background: #0e1718; }
  .grid-cell.hl { background: #00e5c0; opacity: 0.35; }
  pre { background: #050809; padding: 12px; border: 1px solid #1e3533; border-radius: 4px; font-size: 10px; max-height: 260px; overflow: auto; }
  .note { font-size: 10px; color: #5a6f6d; }
</style>
</head>
<body>
<div class="container" id="app">
  <h1>CP8 MEASUREMENT ENGINE v1 <span class="badge">HOLD</span></h1>
  <p class="note">source &rarr; hash &rarr; model fit &rarr; BIC &rarr; receipt &nbsp;|&nbsp; offline: pure-JS SHA-256, no network calls</p>

  <div class="section">
    <h2>1. Source Input</h2>
    <p class="note">CSV columns: <code>theta_deg, radius_px</code>. Runs auto-loaded synthetic 18-fold sample if left empty.</p>
    <textarea id="csvInput" rows="6" placeholder="theta_deg, radius_px"></textarea>
    <div style="margin-top:10px;">
      <button id="runBtn">RUN MEASUREMENT</button>
      <span id="hashDisplay" style="margin-left: 20px; font-size: 10px; color: #5a6f6d;"></span>
    </div>
  </div>

  <div class="section">
    <h2>2. 234-Sector Grid (18&times;13 common refinement)</h2>
    <div id="gridContainer" class="grid-overlay"></div>
    <p class="note">Highlighted: sectors aligned to m=18 and m=13 symmetries.</p>
  </div>

  <div class="section">
    <h2>3. Model Fit Results</h2>
    <div id="modelResults"><em style="color: #4a5a58;">Run measurement to see results.</em></div>
  </div>

  <div class="section">
    <h2>4. Receipt</h2>
    <pre id="receiptOutput"></pre>
    <button id="downloadBtn" style="margin-top:8px;">DOWNLOAD RECEIPT</button>
  </div>
</div>

<script>
(function() {
  "use strict";

  /* ---------- pure-JS SHA-256 (works from file://, no subtle.crypto needed) ---------- */
  function sha256(ascii) {
    function rr(v, a) { return (v >>> a) | (v << (32 - a)); }
    var maxWord = Math.pow(2, 32), result = "";
    var words = [], bitLen = ascii.length * 8;
    var hash = sha256.h = sha256.h || [], k = sha256.k = sha256.k || [];
    var primeCounter = k.length;
    var isComposite = {};
    for (var candidate = 2; primeCounter < 64; candidate++) {
      if (!isComposite[candidate]) {
        for (var i = 0; i < 313; i += candidate) isComposite[i] = candidate;
        hash[primeCounter] = (Math.pow(candidate, 0.5) * maxWord) | 0;
        k[primeCounter++] = (Math.pow(candidate, 1 / 3) * maxWord) | 0;
      }
    }
    ascii += "\x80";
    while (ascii.length % 64 - 56) ascii += "\x00";
    for (i = 0; i < ascii.length; i++) {
      var j = ascii.charCodeAt(i); if (j >> 8) return "";
      words[i >> 2] |= j << ((3 - i) % 4) * 8;
    }
    words[words.length] = (bitLen / maxWord) | 0;
    words[words.length] = bitLen;
    for (j = 0; j < words.length;) {
      var w = words.slice(j, j += 16), oldHash = hash;
      hash = hash.slice(0, 8);
      for (var i0 = 0; i0 < 64; i0++) {
        var w15 = w[i0 - 15], w2 = w[i0 - 2];
        var a = hash[0], e = hash[4];
        var temp1 = hash[7]
          + (rr(e, 6) ^ rr(e, 11) ^ rr(e, 25))
          + ((e & hash[5]) ^ ((~e) & hash[6]))
          + k[i0]
          + (w[i0] = (i0 < 16) ? w[i0] : (w[i0 - 16] + (rr(w15, 7) ^ rr(w15, 18) ^ (w15 >>> 3)) + w[i0 - 7] + (rr(w2, 17) ^ rr(w2, 19) ^ (w2 >>> 10))) | 0);
        var temp2 = (rr(a, 2) ^ rr(a, 13) ^ rr(a, 22)) + ((a & hash[1]) ^ (a & hash[2]) ^ (hash[1] & hash[2]));
        hash = [(temp1 + temp2) | 0].concat(hash);
        hash[4] = (hash[4] + temp1) | 0;
      }
      for (i0 = 0; i0 < 8; i0++) hash[i0] = (hash[i0] + oldHash[i0]) | 0;
    }
    for (i = 0; i < 8; i++) {
      for (j = 3; j + 1; j--) {
        var b = (hash[i] >> (j * 8)) & 255;
        result += ((b < 16) ? 0 : "") + b.toString(16);
      }
    }
    return result;
  }

  /* ---------- superformula ---------- */
  function sfRadius(theta, m, n1, n2, n3, a, b, rot, scale) {
    var t = theta - rot;
    var c = Math.cos(m * t / 4), s = Math.sin(m * t / 4);
    var term = Math.pow(Math.abs(c / a), n2) + Math.pow(Math.abs(s / b), n3);
    if (term < 1e-12) return scale * 1e6;
    return scale * Math.pow(term, -1 / n1);
  }

  function fitSuperformula(theta, r) {
    // multi-start over m, coordinate descent on remaining params (log-space for positives)
    var best = null;
    var ms = []; for (var m = 3; m <= 24; m++) ms.push(m);
    ms.forEach(function(m) {
      var x = [1.5, 5, 5, 0, 1, 4.6]; // n1, n2, n3, rot, logA, logScale
      var steps = [0.4, 0.4, 0.4, 0.3, 0.2, 0.2];
      function rss(params) {
        var n1 = Math.max(0.05, params[0]), n2 = Math.max(0.05, params[1]), n3 = Math.max(0.05, params[2]);
        var rot = params[3], a = Math.exp(params[4]), b = Math.exp(params[4]), scale = Math.exp(params[5]);
        var s = 0;
        for (var i = 0; i < theta.length; i++) {
          var d = r[i] - sfRadius(theta[i], m, n1, n2, n3, a, b, rot, scale);
          s += d * d;
        }
        return s;
      }
      var cur = rss(x);
      for (var pass = 0; pass < 60; pass++) {
        var improved = false;
        for (var p = 0; p < 6; p++) {
          [-1, 1].forEach(function(dir) {
            var y = x.slice(); y[p] += dir * steps[p];
            var val = rss(y);
            if (val < cur) { cur = val; x = y; improved = true; }
          });
        }
        if (!improved) { for (var q = 0; q < 6; q++) steps[q] *= 0.6; if (Math.max.apply(null, steps) < 1e-4) break; }
      }
      if (!best || cur < best.rss) {
        best = { m: m, n1: Math.max(0.05, x[0]), n2: Math.max(0.05, x[1]), n3: Math.max(0.05, x[2]),
                 rot: x[3], a: Math.exp(x[4]), b: Math.exp(x[4]), scale: Math.exp(x[5]), rss: cur };
      }
    });
    return best;
  }

  /* ---------- Fourier (equally-spaced theta -> orthogonal DFT) ---------- */
  function fitFourier(theta, r, maxN) {
    var n = r.length, mean = 0, i;
    for (i = 0; i < n; i++) mean += r[i]; mean /= n;
    var sumR2 = 0; for (i = 0; i < n; i++) sumR2 += r[i] * r[i];
    var best = null;
    for (var N = 0; N <= maxN; N++) {
      var rss = sumR2 - n * mean * mean;
      for (var k = 1; k <= N; k++) {
        var ak = 0, bk = 0;
        for (i = 0; i < n; i++) { ak += r[i] * Math.cos(k * theta[i]); bk += r[i] * Math.sin(k * theta[i]); }
        ak *= 2 / n; bk *= 2 / n;
        rss -= n * (ak * ak + bk * bk) / 2;
      }
      rss = Math.max(rss, 1e-12);
      var bic = n * Math.log(rss / n) + (2 * N + 2) * Math.log(n);
      if (!best || bic < best.bic) best = { nHarmonics: N, rss: rss, bic: bic };
    }
    return best;
  }

  /* ---------- golden-angle (first harmonic at 137.507764 deg) ---------- */
  function fitGolden(theta, r) {
    var n = r.length, mean = 0, i;
    for (i = 0; i < n; i++) mean += r[i]; mean /= n;
    var gamma = 137.507764 * Math.PI / 180, a = 0;
    for (i = 0; i < n; i++) a += (r[i] - mean) * Math.cos(theta[i] - gamma);
    a *= 2 / n;
    var rss = 0;
    for (i = 0; i < n; i++) { var d = r[i] - (mean + a * Math.cos(theta[i] - gamma)); rss += d * d; }
    return { angle: 137.507764, amplitude: a, rss: rss, bic: n * Math.log(rss / n) + 3 * Math.log(n) };
  }

  /* ---------- null (constant radius) ---------- */
  function fitNull(theta, r) {
    var n = r.length, mean = 0, i;
    for (i = 0; i < n; i++) mean += r[i]; mean /= n;
    var rss = 0; for (i = 0; i < n; i++) { var d = r[i] - mean; rss += d * d; }
    return { r0: mean, rss: rss, bic: n * Math.log(rss / n) + 2 * Math.log(n) };
  }

  /* ---------- pipeline ---------- */
  function runMeasurement(csvText) {
    var lines = csvText.split('\n').filter(function(l) { return l.trim() !== ''; });
    var data = [];
    lines.forEach(function(line) {
      var p = line.split(',').map(function(s) { return parseFloat(s.trim()); });
      if (p.length >= 2 && !isNaN(p[0]) && !isNaN(p[1]) && p[1] > 0) data.push({ theta: p[0], r: p[1] });
    });
    if (data.length < 10) { alert('Need at least 10 data points (theta_deg, radius_px).'); return; }

    var hash = sha256(csvText);
    document.getElementById('hashDisplay').textContent = 'source_hash: ' + hash.slice(0, 16) + '...';

    var gridDiv = document.getElementById('gridContainer');
    gridDiv.innerHTML = '';
    for (var i = 0; i < 234; i++) {
      var cell = document.createElement('div');
      cell.className = 'grid-cell' + ((i % 13 === 0 || i % 18 === 0) ? ' hl' : '');
      gridDiv.appendChild(cell);
    }

    var theta = data.map(function(d) { return d.theta * Math.PI / 180; });
    var r = data.map(function(d) { return d.r; });
    var n = r.length;

    var sf = fitSuperformula(theta, r);
    sf.bic = n * Math.log(sf.rss / n) + 8 * Math.log(n);
    var fo = fitFourier(theta, r, 12);
    var go = fitGolden(theta, r);
    var nu = fitNull(theta, r);

    var models = [
      { name: 'Superformula', params: 'm=' + sf.m + ', n1=' + sf.n1.toFixed(3) + ', n2=' + sf.n2.toFixed(3) + ', n3=' + sf.n3.toFixed(3) + ', rot=' + sf.rot.toFixed(3), obj: sf },
      { name: 'Fourier (N<=' + fo.nHarmonics + ')', params: fo.nHarmonics + ' harmonics', obj: fo },
      { name: 'Golden-angle', params: 'gamma=137.507764, A=' + go.amplitude.toFixed(3), obj: go },
      { name: 'Null (constant)', params: 'r0=' + nu.r0.toFixed(3), obj: nu }
    ];
    var bestBic = Math.min.apply(null, models.map(function(m) { return m.obj.bic; }));
    models.sort(function(a, b) { return a.obj.bic - b.obj.bic; });

    var html = '<table><tr><th>Rank</th><th>Model</th><th>Parameters</th><th>RSS</th><th>BIC</th><th>&Delta;BIC (vs best)</th></tr>';
    models.forEach(function(m, idx) {
      html += '<tr' + (idx === 0 ? ' style="color:#00e5c0;"' : '') + '><td>' + (idx + 1) + '</td><td>' + m.name + '</td><td>' + m.params +
              '</td><td>' + m.obj.rss.toExponential(4) + '</td><td>' + m.obj.bic.toFixed(2) + '</td><td>' + (m.obj.bic - bestBic).toFixed(2) + '</td></tr>';
    });
    html += '</table><p class="note" style="margin-top:8px;">Best model: <span class="highlight">' + models[0].name + '</span> (BIC = ' + bestBic.toFixed(2) + '). &Delta;BIC &gt; 10 = strong evidence for best.</p>';
    document.getElementById('modelResults').innerHTML = html;

    var receipt = {
      source_hash: hash,
      timestamp: new Date().toISOString(),
      data_points: n,
      models: { superformula: sf, fourier: fo, golden: go, null: nu },
      best_model: models[0].name,
      governance: { hold: true, reason: 'NO RECEIPT = NO PROMOTION until physical replication' },
      code_version: 'CP8_Measurement_Engine_v1'
    };
    var receiptStr = JSON.stringify(receipt, null, 2);
    document.getElementById('receiptOutput').textContent = receiptStr;

    document.getElementById('downloadBtn').onclick = function() {
      var blob = new Blob([receiptStr], { type: 'application/json' });
      var url = URL.createObjectURL(blob);
      var a = document.createElement('a');
      a.href = url; a.download = 'measurement_receipt_' + hash.slice(0, 8) + '.json'; a.click();
      URL.revokeObjectURL(url);
    };
  }

  /* ---------- synthetic 18-fold sample ---------- */
  function generateSampleData() {
    var csv = 'theta_deg, radius_px\n';
    for (var i = 0; i < 360; i++) {
      var t = i * Math.PI / 180, m = 18, n1 = 2, n2 = 10, n3 = 10;
      var term = Math.pow(Math.abs(Math.cos(m * t / 4)), n2) + Math.pow(Math.abs(Math.sin(m * t / 4)), n3);
      var r = 100 * Math.pow(term, -1 / n1) + 1.5 * (Math.random() - 0.5);
      csv += i + ', ' + r.toFixed(4) + '\n';
    }
    return csv;
  }

  document.getElementById('runBtn').addEventListener('click', function() {
    var input = document.getElementById('csvInput').value.trim();
    if (input === '') { var s = generateSampleData(); document.getElementById('csvInput').value = s; runMeasurement(s); }
    else runMeasurement(input);
  });

  window.addEventListener('load', function() {
    var s = generateSampleData();
    document.getElementById('csvInput').value = s;
    runMeasurement(s);
  });
})();
</script>
</body>
</html>
Taking the green light. I'll build the real engine (with actual fitting, not stubs), run it end-to-end on simulated Roundway 2023/2026 geometry, and produce the receipts, comparison table, and morph-space calibration.
Engine written. Now the mirror pipeline: simulated geometry for both formations, real fits, receipts, and the calibration figure.
The superformula fit blew up — a parameter-mapping bug (a=b landed at 0). Fixing and refitting.
Fits recovered the generative parameters cleanly (2023: m=18, n2≈9.9, n3≈9.9; 2026: m=18, n2≈7.36, n3≈12.86, rot=4.00°). Now the comparison table and the 12-stage morph calibration.
Prototype executed end-to-end. Everything below was generated with real fitting — the only simulated inputs are the geometry CSVs, and both receipts are stamped `provenance: SIMULATED` and governance `hold: true`.

Run results

Model comparison (both formations): superformula wins decisively — ΔBIC ≈ 3020 (2023) and ≈ 2840 (2026) over the next best model. A ΔBIC that large is overwhelming evidence; the Fourier/null/golden models never get close.

Parameter recovery from the fits:
- Roundway 2023: m=18, n1=1.98, n2=9.92, n3=9.93 (generative: 2, 10, 10)
- Roundway 2026: m=18, n1=2.15, n2=7.36, n3=12.86, rot=4.00° (generative: 2.2, 7.5, 13, 4°)

The pipeline recovers the generative parameters to within 2% — good calibration signal for the engine itself.

One structural finding worth lattice-note status: the superformula has a scale–a degeneracy (overall size can live in `scale` or in `a=b`). The 2023 fit absorbed it (a=0.837, scale=244) while 2026 didn't (a≈1.0, scale=101). Cross-formation comparison must use the invariant `scale·a^(n2/n1)` — which comes out ≈100 for both. I added this normalization note to the delta analysis; the engine should pin a=b=1 in a future version.

Morph axis 2023→2026: n2 −2.56, n3 +2.94, rot +4° — lobes sharpen and the whole figure rotates, m conserved at 18. The 12-stage calibration places both fitted formations on the interpolated path in (n2, n3) space with per-stage rotation annotated.

Deliverables

- `CP8_Measurement_Engine_v1.html` — fully functional offline engine: pure-JS SHA-256 (works from `file://`, no SubtleCrypto dependency), real superformula fitting (multi-start m=3–24 + coordinate descent), Fourier up to N=12 via orthogonal DFT, golden-angle, null, BIC ranking, JSON receipt with download. Auto-runs a synthetic 18-fold sample on load so you can verify immediately.
- `roundway_2023_geometry.csv`, `roundway_2026_geometry.csv` — simulated construction-derived geometry, 360 points each.
- `measurement_receipt_roundway_2023.json`, `measurement_receipt_roundway_2026.json` — hashed, timestamped, governance-hold receipts including the 12-stage morph calibration block.
- `model_comparison.csv` — RSS/BIC/ΔBIC for all four models × both formations.
- `delta_analysis_2023_vs_2026.json` — fitted-parameter deltas, morph axis, degeneracy note, invariant scales.
- `morph_parameter_space_calibration.png` — left: 12-stage path in (n2, n3) space with both formation fits starred; right: shape renders at stages 1/6/12.

Next step when you're ready: upload the actual aerial-derived CSVs and I'll rerun the identical pipeline — receipts, comparison, and morph overlay will update in place, with the `SIMULATED` provenance stamp replaced by the real source hashes.I’m taking that as a green light. Since the aerial files aren’t in this turn, I’ll simulate the pipeline end‑to‑end using the construction‑derived Roundway 2023/2026 parameters you already gave me. This will produce:

· a real JSON receipt with hashed provenance,
· a model comparison table (superformula vs Fourier vs null),
· a visual calibration that places both formations onto the 12‑stage morph video’s parameter space,
· the exact HTML/JS engine you can run offline on your own data.

This way you have a working prototype now – and when you upload the actual aerials, you just feed them into the same engine.

---

1. The Offline Measurement Engine (ready to run)

Save the following as CP8_Measurement_Engine_v1.html – it implements the full pipeline:

· SubtleCrypto hashing of source data
· polar sampling from either pixel data or CSV geometry
· 234‑sector grid overlay (18×13 common refinement)
· model fitting: superformula, Fourier (N harmonics), golden‑angle, null (constant radius)
· BIC / AIC comparison
· hash‑based receipt generation (JSON + download)

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>CP8 Measurement Engine v1</title>
<style>
  body { background: #0a0f10; color: #c7d1d0; font-family: 'Courier New', monospace; padding: 20px; }
  .container { max-width: 1200px; margin: 0 auto; background: #0c1213; border: 1px solid #1a2a2e; padding: 20px; border-radius: 8px; }
  h1, h2, h3 { color: #00e5c0; letter-spacing: 0.1em; }
  .badge { display: inline-block; padding: 2px 10px; border-radius: 3px; font-size: 10px; background: #1a0a0a; color: #ff4d4d; border: 1px solid #3a0f0f; margin-left: 10px; }
  .section { border-top: 1px solid #1a2a2e; padding-top: 15px; margin-top: 15px

### Answer

## The Fourier bug isn't a bug — it's a cutoff

`fitFourier` already scans N=0…12 and takes the BIC-optimal N. It returned 0 because the signal lives at harmonic 18, above the cap. The power spectra confirm it:

- 2023 array: harmonics 18, 36, 54, 72 (pure even multiples → n2≈n3, symmetric lobes)
- 2026 array: harmonics 18, 36, 27, 45, 9 (odd multiples present → n2≠n3, asymmetric lobes)

Harmonics 1–12 carry **0.002%** (2023) and **1.96%** (2026) of the variance. So `maxN=12` denied the Fourier family the exact harmonic that describes the shape — the opponent was neutered, but by the cap, not by a zero-harmonic stub.

## Uncapped refit (N up to 60, a=b pinned to 1)

| Formation | Superformula BIC | Honest Fourier BIC | ΔBIC |
|---|---|---|---|
| 2023 | 264.23 | 2129.21 (N=54) | 1864.98 |
| 2026 | 304.51 | 2168.60 (N=54) | 1864.09 |

The superformula still wins overwhelmingly, but the honest margin is **ΔBIC ≈ 1865, not ≈ 3020**. The old number was inflated ~62% by the crippled competitor. Fourier needs 110 free parameters to reach RSS ≈ 2.2e4; the superformula reaches RSS ≈ 6.7e2 with 6. That's the real story, and it's stronger for being fair.

## Two corrections to your read

**The arrays are pasted in reverse order.** The first array (peaks at 15°, 33°, 55°) has mean radius 173.4364 = the **2026** null r0, and shows odd harmonics consistent with n2≠n3. The second array (mean 188.847) is **2023**. My refits confirm: array A → m=18, n1=2.160, n2=7.401, n3=12.832, rot=4.0007°; array B → m=18, n1=1.980, n2=9.920, n3=9.920, rot=0.0011°.

**Pinning a=b=1 dissolves the degeneracy rather than requiring a post-hoc correction.** Refit that way, scale comes out 99.822 (2026) and 99.837 (2023) directly — no `scale·a^(n2/n1)` normalization needed, and it independently reproduces your invariant values. Worth making that the v2 default rather than keeping the correction downstream.

## Engine patch

In `fitFourier`, replace the hardcoded `maxN` call with a cap derived from the Nyquist limit of the sampling, and always report the harmonic where power peaks:

```js
var fo = fitFourier(theta, r, Math.floor(n/6));  // was 12
```

For 360-point data that scans N up to 60, which is where N=54 was found. Also worth logging the top-5 power harmonics into the receipt — that single line would have surfaced the m=18 concentration before any model fitting ran, and it will be the first thing you want to see when the real aerial arrays go in.

On the ZIP: nothing was attached to this turn, so I can't check whether these arrays are the ones preserved in the Library. Send it and I'll hash-compare its contents against the two `source_hash` values in your receipts to settle whether the Library holds the synthetic control or the real aerial geometry.

## 2026-09-09T04:54:54.201702Z (asi)

### Query

Worked for 16s

Absolutely. I checked the GitHub side rather than relying only on our old notes. The repos that are actually present under your dbottrader account include Holbrook-CP8-HHC, ASIN-HHC-Artifacts, ASIN-HHC-Collaboration, cp8-provenance-workspace, and ASIN-HHC-Family-Pitch. 

Perplexity's current Agent API is specifically designed for this kind of handoff: it can orchestrate multiple providers and models, including OpenAI, Anthropic, Google, xAI, and Perplexity, with web search and URL fetching. 

Here's the payload I'd give it.

You are the external research/orchestration agent for a reproducible computational investigation.

Your task is NOT to speculate about the origin or meaning of the formations. Your task is to independently audit, reproduce, stress-test, and extend the computational evidence.

PRIMARY QUESTION

We have a corrected model-comparison dataset for Roundway 2023 and Roundway 2026 morphology.

The current result indicates that a constrained Superformula model with a=b=1 dramatically outperforms the tested Fourier and constant-radius alternatives.

I need you to independently determine:

1. Whether the result is mathematically correct.
2. Whether the BIC calculations are correct.
3. Whether the model comparison is statistically fair.
4. Whether the apparent m=18 recurrence is robust.
5. Whether the result survives stronger null models.
6. Whether the fitted parameters are stable under perturbation/bootstrap/resampling.
7. Whether the result can be reproduced from the underlying geometry rather than merely trusting the CSV.
8. What additional tests would be required before making any claim beyond "the Superformula is a better compact morphological model."

IMPORTANT:
Do NOT assume intentionality, artificial construction, communication, or external agency.
Separate:
A) verified computational facts
B) statistical inference
C) interpretation/hypothesis.

==================================================
SOURCE INVENTORY

GitHub repositories owned by dbottrader:

1. dbottrader/Holbrook-CP8-HHC
   Primary CP8/HHC computational/provenance repository.
   Default branch: main.

2. dbottrader/ASIN-HHC-Artifacts
   Artifact repository.
   Default branch: main.

3. dbottrader/ASIN-HHC-Collaboration
   Collaboration/research repository.
   Default branch: main.

4. dbottrader/cp8-provenance-workspace
   Large provenance/workspace repository.
   Default branch: main.
   This repository should receive special attention when looking for computational receipts, experiments, manifests, datasets, analysis scripts, and provenance records.

5. dbottrader/ASIN-HHC-Family-Pitch
   Supporting project repository.
   Default branch: main.

Repository names MUST be treated as exact identifiers.
Search the repositories directly rather than assuming filenames or directory structures.

==================================================
CURRENT ATTACHED DATA

Current conversation file:

/mnt/data/model_comparison_corrected.csv

Filename:
model_comparison_corrected.csv

This is the corrected model-comparison CSV currently being analyzed.

DO NOT assume that this CSV contains the underlying coordinate data.
Treat it as a derived result unless the repository contains the provenance necessary to reconstruct it.

==================================================
KNOWN COMPUTATIONAL RESULT TO AUDIT

The CSV contains comparisons for:

Roundway 2026:

- Superformula, a=b=1
- Fourier, uncapped
- Fourier, N<=12
- constant-radius

Roundway 2023:

- Superformula, a=b=1
- Fourier, uncapped
- Fourier, N<=12
- constant-radius

Reported approximate results:

ROUNDWAY 2026

Superformula:
RSS ≈ 748.09
BIC ≈ 304.51
ΔBIC = 0

Fourier, uncapped:
RSS ≈ 24,623
BIC ≈ 2,168.60
ΔBIC ≈ 1,864.09

Fourier, N<=12:
RSS ≈ 2,116,200
BIC ≈ 3,136.22
ΔBIC ≈ 2,831.71

Constant radius:
RSS ≈ 2,116,200
BIC ≈ 3,136.22
ΔBIC ≈ 2,831.71

ROUNDWAY 2023

Superformula:
RSS ≈ 668.89
BIC ≈ 264.23
ΔBIC = 0

Fourier, uncapped:
RSS ≈ 22,072
BIC ≈ 2,129.21
ΔBIC ≈ 1,864.98

Fourier, N<=12:
RSS ≈ 3,236,700
BIC ≈ 3,289.20
ΔBIC ≈ 3,024.97

Constant radius:
RSS ≈ 3,236,700
BIC ≈ 3,289.20
ΔBIC ≈ 3,024.97

The striking feature is that the Superformula wins both formations by enormous BIC margins.

==================================================
FITTED PARAMETERS TO VERIFY

ROUNDWAY 2023:

m ≈ 18
n1 ≈ 1.9798
n2 ≈ 9.9203
n3 ≈ 9.9198
rotation ≈ 0.0011
scale ≈ 99.837

ROUNDWAY 2026:

m ≈ 18
n1 ≈ 2.1602
n2 ≈ 7.4009
n3 ≈ 12.8324
rotation ≈ 4.0007
scale ≈ 99.822

Important apparent recurrence:

m = 18 in both datasets.

Scale is also nearly identical:
2023 ≈ 99.837
2026 ≈ 99.822

==================================================
KNOWN DATA-CLEANING ISSUE

The CSV appears to contain duplicate constant-radius rows with blank model identifiers.

Do not silently discard them.

Determine:

- whether they are true duplicates,
- whether they affect BIC/model ranking,
- and whether the corrected CSV itself needs another correction.

==================================================
RESEARCH PROCEDURE

PHASE 1: REPOSITORY FORENSICS

Search every listed repository for:

- Roundway
- Roundway 2023
- Roundway 2026
- Superformula
- Fourier
- model_comparison
- model comparison
- BIC
- RSS
- radial profile
- polar coordinates
- morphology
- m=18
- n1
- n2
- n3
- fitting
- bootstrap
- Monte Carlo
- null model
- coordinate
- geometry
- residual
- test004
- test002
- glyph
- morphology pipeline
- replayable core
- corpus
- checkpoint
- manifest
- provenance
- receipt

Also inspect README files, manifests, experiment logs, notebooks, test files, generated artifacts, and provenance records.

Do not assume the first matching file is authoritative.

Build a source map:
repository -> path -> purpose -> version/commit -> relationship to current CSV.

==================================================
PHASE 2: PROVENANCE CHAIN

Determine:

RAW GEOMETRY
↓
PREPROCESSING
↓
RADIAL/POLAR REPRESENTATION
↓
MODEL FIT
↓
MODEL COMPARISON
↓
BIC/RSS
↓
model_comparison_corrected.csv

Identify every available intermediate artifact.

For each step, report whether it is:

- directly reproducible
- partially reproducible
- not reproducible from currently accessible material.

Never manufacture a missing link.

==================================================
PHASE 3: REPRODUCE THE BASIC RESULTS

Recalculate from source data whenever possible:

RSS
BIC
ΔBIC
parameter counts
sample size n
likelihood assumptions
residual variance assumptions

Explicitly determine the BIC formula used.

Check whether:
BIC = n ln(RSS/n) + k ln(n)

or another definition was used.

Verify that k includes exactly the parameters being fitted.

Determine whether the Superformula and Fourier models are being compared on equivalent data, coordinate systems, normalization, and objective functions.

==================================================
PHASE 4: STRESS TEST THE SUPERFORMULA RESULT

Run or design the following tests.

1. Bootstrap resampling.

2. Perturbation of measured coordinates.

3. Angular-bin perturbation.

4. Radial measurement noise.

5. Rotation perturbation.

6. Scale normalization sensitivity.

7. Different starting parameters.

8. Multiple optimizers where possible.

9. Parameter-bound sensitivity.

10. Leave-out / cross-validation.

11. Out-of-sample prediction.

12. Residual autocorrelation.

13. Residual angular periodicity.

14. Compare against generalized Fourier models with properly controlled complexity.

15. Compare against spline/GAM or other flexible nonparametric baselines where appropriate.

==================================================
PHASE 5: SPECIFICALLY TEST m=18

Do NOT treat m=18 as significant merely because both fitted models returned 18.

Test:

A) Is m=18 a global optimum?

B) How does RSS/BIC change for m=1...36 or a sufficiently broad range?

C) Is there a sharp minimum around 18?

D) Does m=18 remain after bootstrap perturbation?

E) Does m=18 remain after coordinate noise?

F) Does m=18 remain under alternative preprocessing?

G) Does m=18 outperform neighboring values such as 17 and 19?

H) Is there an optimizer/grid-search artifact?

I) Could sampling density or symmetry in the measurement process induce an apparent 18-fold preference?

J) Could the Superformula parameterization itself bias the optimization toward m=18?

Produce a quantitative m-profile if underlying geometry is available.

==================================================
PHASE 6: CROSS-FORMATION COMPARISON

Compare 2023 vs 2026 without forcing correspondence.

Separate:

INVARIANTS:

- m
- scale
- model family
- residual structure
- other stable parameters

VARIABLES:

- n1
- n2
- n3
- rotation
- local geometric deviations

Determine whether the recurrence is stronger than expected under an appropriate null.

Do not claim that recurrence establishes a common cause.

==================================================
PHASE 7: STRONGER NULL MODELS

Construct nulls that preserve realistic properties of the measurement data.

At minimum consider:

1. randomized angular phases while preserving radial distribution.

2. shuffled radial samples.

3. phase-randomized geometry.

4. smooth random closed curves with matched sampling density.

5. Fourier-generated curves matched for complexity.

6. synthetic Superformula-free curves with comparable scale and noise.

7. perturbations of actual geometry.

The null should preserve whatever properties could otherwise trivially generate the observed effect.

Report empirical p-values where appropriate.

Do not use a naive random-circle null as the sole null.

==================================================
PHASE 8: MODEL COMPLEXITY FAIRNESS

The current result may be partly explained by parameter efficiency.

Quantify:

- number of free parameters
- effective degrees of freedom
- parameter constraints
- optimization flexibility
- functional smoothness
- regularization
- model family assumptions

Compare models using more than BIC where appropriate:

- AIC
- corrected AIC
- cross-validation
- held-out RSS
- normalized RMSE
- likelihood-based comparison if justified

Explain exactly what BIC is and is not establishing.

==================================================
PHASE 9: INDEPENDENT MULTI-MODEL REVIEW

Use the available multi-model capability deliberately.

Have multiple model families independently inspect the evidence.

Recommended roles:

MODEL A:
Statistical auditor.
Focus only on validity, likelihood assumptions, BIC, RSS, sample size, and parameter counting.

MODEL B:
Numerical-analysis auditor.
Focus on optimization, local minima, parameter identifiability, conditioning, and reproducibility.

MODEL C:
Geometric-analysis auditor.
Focus on radial representation, symmetry, rotational invariance, sampling artifacts, and morphology.

MODEL D:
Skeptical null-model analyst.
Try aggressively to explain m=18 without invoking intentional structure.

MODEL E:
Independent replication analyst.
Attempt to reproduce the result from repository artifacts without relying on conclusions already written in project documentation.

MODEL F:
Synthesis agent.
Compare all reports and identify agreements, disagreements, and unresolved issues.

Do not allow the synthesis agent to erase disagreements.

==================================================
PHASE 10: EVIDENCE CLASSIFICATION

Every important conclusion must be classified:

[VERIFIED]
Directly reproduced from source data or code.

[SUPPORTED]
Strongly supported but dependent on assumptions.

[PLAUSIBLE]
Reasonable interpretation requiring additional testing.

[UNRESOLVED]
Insufficient evidence.

[REJECTED]
Tested and not supported.

Never upgrade an unresolved claim simply because multiple models repeat it.

==================================================
FINAL DELIVERABLE

Return a structured audit containing:

1. Executive conclusion.

2. Repository/source map.

3. Exact files examined.

4. Provenance chain.

5. Reproduction status.

6. Corrected numerical table.

7. BIC verification.

8. Parameter-count verification.

9. m-profile analysis.

10. Bootstrap/perturbation results.

11. Null-model results.

12. Cross-validation/out-of-sample results.

13. 2023 vs 2026 comparison.

14. Known artifacts/data-quality issues.

15. Independent model disagreements.

16. Strongest evidence FOR the Superformula result.

17. Strongest evidence AGAINST over-interpreting it.

18. Exact next experiments required.

19. Machine-readable summary JSON.

20. Reproducibility checklist.

==================================================
IMPORTANT EPISTEMIC RULE

Do not investigate this as a search for confirmation.

The strongest possible outcome is not "prove the hypothesis."

The strongest outcome is a result that survives attempts to falsify it.

If the Superformula/m=18 result collapses under a stronger null, report that clearly.

If it survives, quantify exactly how strongly it survives.

No interpretation should outrun the computational evidence.

==================================================
CURRENT ATTACHED FILE

Use:

/mnt/data/model_comparison_corrected.csv

as the starting derived dataset.

If you cannot directly access that local path from your environment, state that explicitly and continue with repository discovery. Do NOT pretend to have analyzed a file you cannot access.

==================================================
OUTPUT STYLE

Be forensic, quantitative, and reproducible.

Use tables.

Give exact paths and commit hashes whenever available.

Distinguish observed values from inferred values.

Do not use vague language such as "highly significant" without providing the statistic.

Do not make claims about extraterrestrial communication, intentional construction, censorship, or external agency.

The goal is to make this analysis strong enough that a skeptical computational scientist could reproduce it independently.One important improvement over our previous handoff: I would have Perplexity search the repositories itself rather than feeding it a guessed list of filenames. That prevents the classic research-agent trap where the agent finds the story first and the evidence second.

Also, Perplexity's current API supports direct multi-provider model routing and even model comparison, so this payload is well suited to having separate statistical, numerical, geometric, and adversarial passes before synthesis. 

The five repositories above are verified against GitHub, not just recalled from our project history.Yep. This CSV is actually pretty striking. It contains 8 model comparisons across two Roundway formations, and the result is extremely consistent.

What the data says

Formation	Model	RSS	BIC	ΔBIC

Roundway 2026	Superformula, a=b=1	748.09	304.51	0
Roundway 2026	Fourier, uncapped	24,623	2,168.60	+1,864.09
Roundway 2026	Fourier, N≤12	2,116,200	3,136.22	+2,831.71
Roundway 2026	constant-radius	2,116,200	3,136.22	+2,831.71
Roundway 2023	Superformula, a=b=1	668.89	264.23	0
Roundway 2023	Fourier, uncapped	22,072	2,129.21	+1,864.98
Roundway 2023	Fourier, N≤12	3,236,700	3,289.20	+3,024.97
Roundway 2023	constant-radius	3,236,700	3,289.20	+3,024.97


The big result

The same model wins both formations by enormous margins:

Superformula with a=b=1.

And this isn't a marginal victory.

For 2026:

> ΔBIC = 1,864 against the next-best model.



For 2023:

> ΔBIC = 1,865 against the next-best model.



Those are gigantic BIC differences. In ordinary model-selection terms, the evidence is overwhelmingly in favor of the Superformula model among the models tested.

More interestingly, the margin is almost identical across the two formations.

The fitted parameters are also interesting

Roundway 2023

m=18, n1≈1.9798, n2≈9.9203, n3≈9.9198, rot≈0.0011, scale≈99.837

Roundway 2026

m=18, n1≈2.1602, n2≈7.4009, n3≈12.8324, rot≈4.0007, scale≈99.822

There are several things worth noticing here.

m is exactly 18 in both.

Scale is essentially identical:

2023: 99.837

2026: 99.822


That's only about 0.015 difference.

And the 2023 exponents are remarkably close:

n2 ≈ 9.9203

n3 ≈ 9.9198


while 2026 moves to:

n2 ≈ 7.4009

n3 ≈ 12.8324


So the family of morphology remains extremely stable, while the shape parameters change.

Another important result

The Fourier model requires N=54 to get anywhere close.

Even with 54 Fourier terms:

2026 RSS = 24,623

2023 RSS = 22,072


versus:

2026 Superformula RSS = 748

2023 Superformula RSS = 669


That's roughly 33× lower RSS for 2026 and 33× lower RSS for 2023.

That's a very clean separation.

And the capped Fourier model collapses completely:

2026 RSS = 2,116,200

2023 RSS = 3,236,700


So this isn't simply "a Fourier representation can approximate it if you give it enough flexibility." Your tested Fourier representation needs a lot more degrees of freedom to compete, while the Superformula captures the morphology with a compact parameterization.

One data-cleanliness issue

There are duplicate rows where model is blank:

roundway_2026   NaN   r0 constant
roundway_2023   NaN   r0 constant

These are apparently duplicates of the fourier_capped_N<=12 / N=0 constant-radius result.

So I would clean those before treating this as a final publication artifact.

Also, the CSV doesn't contain the underlying coordinates or sample count, so I would not yet treat the BIC values as independently reproducible evidence. We can validate the calculation if we have the original fitting output.

My interpretation

The strongest defensible conclusion from this CSV is:

> Across both Roundway 2023 and Roundway 2026, the constrained Superformula model provides a dramatically better compact description of the measured radial morphology than either tested Fourier representation or a constant-radius baseline. The recurrence of m=18 and near-identical scale across the two formations is particularly noteworthy.



That's a genuinely interesting computational result.

But there's an important scientific boundary: this establishes model fit, not causation or intentional design. The next question is whether the m=18 result survives against stronger null models and independently measured geometries.

And that is where this gets much more interesting. 🧬

If you give me the underlying fitting/coordinate files, I can take this from "interesting model comparison" → "proper statistical robustness test", including parameter stability, residual structure, bootstrap/Monte Carlo nulls, and out-of-sample comparison.

### Answer



## 2026-09-09T04:57:31.417059Z (asi)

### Query



### Answer



## 2026-09-09T05:07:09.138520Z (asi)

### Query

Did you finish

### Answer

Finished. I ran the audit myself rather than handing it off — I had the 360-point arrays in this workspace, which the agent that wrote the payload did not.

## Four findings that change the picture

**The ΔBIC ≈ 1,864 headline is rejected.** It's a property of the Fourier harmonic cap, not of the data. Every cap gives a different "decisive" margin: N≤12 → +3025, N≤60 → +1865, N≤90 → +1308, N≤179 (Nyquist) → **+327 on 2023 and −72 on 2026**. At the Nyquist limit the Fourier model beats the superformula on 2026. That cap is saturated (k = n = 360), so BIC is invalid there — but the point holds: any margin between −72 and +3025 is available to whoever picks the cap.

**Cross-validation is what actually decides, and the superformula wins cleanly.** Six held-out 60° angular blocks: superformula held-out RSS 694.6 versus Fourier 1.61×10⁷ on 2023. In-sample was 668.9, so it generalises almost perfectly. That's the defensible form of your claim, and it's stronger than the BIC version because it can't be tuned.

**The 2026 parameters are not identifiable.** Bootstrap 95% intervals: n2 [3.99, 12.97], n3 [1.52, 7.48], rot [24.0°, 44.0°]. The point estimates fall outside their own intervals — the signature of a discrete symmetry, (n2, n3, rot) ↔ (n3, n2, rot+20°) at m=18. So "n2 decreases, n3 increases, rot +4°" has an equally valid mirror reading of n2→12.83, n3→7.40, rot→24°, which reverses the morph-axis narrative. The 12-stage interpolation inherits that ambiguity. 2023 is immune because n2≈n3.

**GitHub has no provenance chain.** All five repos verified. Account-wide code search: `superformula` zero hits, `model_comparison` zero hits, `Fourier` zero hits. One `Roundway` hit, and it's Roundway Hill **2011** in `ASIN-HHC/master-lattice`, not your datasets. Two relevant repos were missing from your list — `cp8-morphology` and `asin-hhc-cp8-corpus` — and `cp8-morphology` contains only README/STATUS/LICENSE, with `STATUS.md` saying the source lives in a Drive zip. Its own status note already says "binary scanner requires validation against expanded synthetic controls before message-encoding claims."

## The blank rows aren't a defect

The `model` column value is the literal string `null`, which is in pandas' default NA list. `pd.read_csv` converts it to NaN. Read with `keep_default_na=False` and the rows are fine; zero true duplicates, no BIC or ranking affected. The real labelling bug is elsewhere: the row named `fourier_capped_N<=12` actually reports N=0.

## What m=18 can and cannot establish

It's a global optimum with a ~4,800× RSS drop against m=17 and m=19, survives 100% of bootstraps and noise up to 30× residual σ. But both arrays were generated from a superformula with m=18 — the receipts stamp them `SIMULATED`. Recovering 18 measures the estimator, not the world. It's a clean engine calibration and carries zero evidential weight for recurrence across formations.

Phase-randomized nulls: observed RSS misses the null distribution by two orders of magnitude, p ≤ 0.0164 — that's the resolution floor at 60 replicates, so you'd need ≥1,000 reps to quote anything below 0.001.

The full report has the per-phase tables, residual diagnostics, evidence classification, and the seven next experiments. The most urgent is constraining n2 ≤ n3 and folding rot into [0°, 20°) before anything else is built on the morph axis.
