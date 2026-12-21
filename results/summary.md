# Results summary (geometric means of 10 runs; errors lower is better)


## eps1  (density / trip)

| method | stockholm | austin | sf | la | beijing |
|---|---|---|---|---|---|
| AdaTrace | 0.400 / 0.788 (10) | 0.403 / 0.761 (10) | 0.523 / 0.940 (10) | 0.378 / 0.963 (10) | 0.554 / 0.992 (10) |
| DPMarkov | 0.232 / 0.591 (10) | 0.326 / 0.690 (10) | 0.459 / 0.894 (10) | 0.391 / 0.972 (10) | 0.604 / 0.993 (10) |
| LDPTrace | 0.531 / 0.854 (10) | 0.590 / 0.889 (10) | 0.627 / 0.932 (10) | 0.544 / 0.944 (10) | 0.653 / 0.980 (10) |
| PrivTrace_default | 0.210 / 0.546 (10) | 0.267 / 0.618 (10) | 0.584 / 0.970 (10) | 0.399 / 0.956 (10) | 0.682 / 0.998 (10) |
| PrivTrace_fixedL1 | 0.212 / 0.541 (60) | 0.280 / 0.633 (60) | 0.561 / 0.922 (60) | 0.389 / 0.916 (60) | 0.513 / 0.950 (60) |
| PrivTrace_tuned | 0.209 / 0.539 (10) | 0.273 / 0.618 (10) | 0.591 / 0.969 (10) | 0.395 / 0.950 (10) | 0.697 / 0.998 (10) |
| TrajPE:fam_claude_1 | 0.100 / 0.308 (10) | 0.117 / 0.400 (10) | 0.264 / 0.656 (10) | 0.261 / 0.837 (10) | 0.246 / 0.760 (10) |
| TrajPE:fam_claude_2 | 0.100 / 0.309 (10) | 0.118 / 0.414 (10) | 0.278 / 0.655 (10) | 0.246 / 0.831 (10) | 0.272 / 0.761 (10) |
| TrajPE:fam_claude_3 | 0.104 / 0.313 (10) | 0.118 / 0.398 (10) | 0.259 / 0.668 (10) | 0.244 / 0.821 (10) | 0.248 / 0.742 (10) |
| TrajPE:fam_deepseek_1 | 0.102 / 0.306 (10) | 0.119 / 0.399 (10) | 0.242 / 0.602 (10) | 0.289 / 0.764 (10) | 0.322 / 0.803 (10) |
| TrajPE:fam_deepseek_2 | 0.100 / 0.310 (10) | 0.123 / 0.405 (10) | 0.248 / 0.594 (10) | 0.293 / 0.731 (10) | 0.377 / 0.864 (10) |
| TrajPE:fam_deepseek_3 | 0.103 / 0.320 (10) | 0.122 / 0.398 (10) | 0.250 / 0.585 (10) | 0.288 / 0.751 (10) | 0.329 / 0.826 (10) |
| TrajPE:fam_gemini_1 | 0.100 / 0.317 (10) | 0.113 / 0.408 (10) | 0.265 / 0.624 (10) | 0.228 / 0.808 (10) | 0.245 / 0.703 (10) |
| TrajPE:fam_gemini_2 | 0.102 / 0.302 (10) | 0.121 / 0.405 (10) | 0.303 / 0.650 (10) | 0.243 / 0.790 (10) | 0.240 / 0.662 (10) |
| TrajPE:fam_gemini_3 | 0.100 / 0.312 (10) | 0.122 / 0.410 (10) | 0.288 / 0.636 (10) | 0.243 / 0.776 (10) | 0.250 / 0.708 (10) |
| TrajPE:forceT1 | 0.105 / 0.334 (10) | 0.144 / 0.428 (10) | 0.245 / 0.605 (10) | 0.243 / 0.787 (10) | 0.285 / 0.732 (10) |
| TrajPE:hidden_claude | 0.099 / 0.309 (10) | 0.123 / 0.407 (10) | 0.404 / 0.693 (10) | 0.330 / 0.801 (10) | 0.414 / 0.851 (10) |
| TrajPE:hidden_deepseek | 0.104 / 0.330 (10) | 0.127 / 0.422 (10) | 0.385 / 0.718 (10) | 0.363 / 0.773 (10) | 0.402 / 0.819 (10) |
| TrajPE:hidden_gemini | 0.102 / 0.314 (10) | 0.122 / 0.413 (10) | 0.407 / 0.681 (10) | 0.356 / 0.770 (10) | 0.453 / 0.828 (10) |
| TrajPE:nodata_hidden_claude | 0.539 / 0.950 (10) | 0.588 / 0.985 (10) | 0.511 / 0.951 (10) | 0.496 / 0.938 (10) | 0.576 / 0.967 (10) |
| TrajPE:nodata_primary | 0.567 / 0.935 (10) | 0.598 / 0.950 (10) | 0.366 / 0.863 (10) | 0.408 / 0.863 (10) | 0.535 / 0.939 (10) |
| TrajPE:oneday | 0.097 / 0.302 (10) | 0.118 / 0.406 (10) | 0.247 / 0.612 (10) | 0.248 / 0.791 (10) | 0.286 / 0.743 (10) |
| TrajPE:primary | 0.101 / 0.304 (10) | 0.120 / 0.408 (10) | 0.245 / 0.605 (10) | 0.243 / 0.787 (10) | 0.285 / 0.732 (10) |
| TrajPE:split1 | 0.100 / 0.312 (10) | 0.117 / 0.404 (10) | 0.232 / 0.588 (10) | 0.263 / 0.798 (10) | 0.269 / 0.714 (10) |
| TrajPE:split2 | 0.098 / 0.304 (10) | 0.121 / 0.407 (10) | 0.228 / 0.589 (10) | 0.259 / 0.782 (10) | 0.291 / 0.756 (10) |
| TrajPE:split3 | 0.100 / 0.307 (10) | 0.123 / 0.417 (10) | 0.231 / 0.602 (10) | 0.250 / 0.787 (10) | 0.301 / 0.775 (10) |
| TrajPE:split4 | 0.096 / 0.305 (10) | 0.117 / 0.398 (10) | 0.227 / 0.585 (10) | 0.262 / 0.793 (10) | 0.281 / 0.760 (10) |
| TrajPE:split5 | 0.094 / 0.299 (10) | 0.116 / 0.403 (10) | 0.229 / 0.599 (10) | 0.262 / 0.796 (10) | 0.268 / 0.707 (10) |
| TrajPE:swap | 0.101 / 0.317 (10) | 0.122 / 0.401 (10) | 0.342 / 0.668 (10) | 0.468 / 0.883 (10) |  |

## eps0.5  (density / trip)

| method | stockholm | austin | sf | la | beijing |
|---|---|---|---|---|---|
| AdaTrace | 0.439 / 0.816 (10) | 0.466 / 0.815 (10) | 0.552 / 0.961 (10) | 0.392 / 0.974 (10) | 0.561 / 0.995 (10) |
| DPMarkov | 0.266 / 0.648 (10) | 0.366 / 0.739 (10) | 0.524 / 0.939 (10) | 0.433 / 0.984 (10) | 0.637 / 0.996 (10) |
| LDPTrace | 0.579 / 0.878 (10) | 0.629 / 0.922 (10) | 0.665 / 0.947 (10) | 0.590 / 0.955 (10) | 0.704 / 0.994 (10) |
| PrivTrace_default | 0.219 / 0.543 (10) | 0.286 / 0.634 (10) | 0.599 / 0.968 (10) | 0.404 / 0.952 (10) | 0.679 / 0.996 (10) |
| PrivTrace_fixedL1 | 0.212 / 0.535 (10) | 0.294 / 0.637 (10) | 0.598 / 0.933 (10) | 0.420 / 0.923 (10) | 0.561 / 0.963 (10) |
| PrivTrace_tuned | 0.221 / 0.541 (10) | 0.283 / 0.639 (10) | 0.595 / 0.969 (10) | 0.409 / 0.953 (10) | 0.694 / 0.997 (10) |
| TrajPE:primary | 0.114 / 0.331 (10) | 0.142 / 0.423 (10) | 0.261 / 0.625 (10) | 0.268 / 0.796 (10) | 0.326 / 0.766 (10) |

## eps2  (density / trip)

| method | stockholm | austin | sf | la | beijing |
|---|---|---|---|---|---|
| AdaTrace | 0.360 / 0.751 (10) | 0.383 / 0.760 (10) | 0.503 / 0.929 (10) | 0.358 / 0.947 (10) | 0.527 / 0.987 (10) |
| DPMarkov | 0.206 / 0.556 (10) | 0.295 / 0.652 (10) | 0.408 / 0.852 (10) | 0.360 / 0.956 (10) | 0.560 / 0.981 (10) |
| LDPTrace | 0.473 / 0.821 (10) | 0.541 / 0.865 (10) | 0.572 / 0.924 (10) | 0.464 / 0.934 (10) | 0.604 / 0.959 (10) |
| PrivTrace_default | 0.197 / 0.532 (10) | 0.258 / 0.615 (10) | 0.587 / 0.971 (10) | 0.382 / 0.957 (10) | 0.691 / 0.996 (10) |
| PrivTrace_fixedL1 | 0.201 / 0.541 (10) | 0.259 / 0.617 (10) | 0.558 / 0.929 (10) | 0.371 / 0.929 (10) | 0.485 / 0.956 (10) |
| PrivTrace_tuned | 0.199 / 0.539 (10) | 0.256 / 0.612 (10) | 0.581 / 0.969 (10) | 0.394 / 0.958 (10) | 0.712 / 0.996 (10) |
| TrajPE:forceT1 | 0.107 / 0.342 (10) | 0.147 / 0.436 (10) | 0.242 / 0.609 (10) | 0.231 / 0.781 (10) | 0.248 / 0.726 (10) |
| TrajPE:nodata_hidden_claude | 0.525 / 0.961 (10) | 0.617 / 0.982 (10) | 0.724 / 0.981 (10) | 0.617 / 0.974 (10) | 0.584 / 0.976 (10) |
| TrajPE:nodata_primary | 0.530 / 0.894 (10) | 0.599 / 0.952 (10) | 0.660 / 0.951 (10) | 0.620 / 0.950 (10) | 0.550 / 0.947 (10) |
| TrajPE:primary | 0.089 / 0.303 (10) | 0.108 / 0.388 (10) | 0.258 / 0.563 (10) | 0.364 / 0.852 (10) | 0.248 / 0.726 (10) |

## eps4  (density / trip)

| method | stockholm | austin | sf | la | beijing |
|---|---|---|---|---|---|
| AdaTrace | 0.350 / 0.738 (10) | 0.373 / 0.753 (10) | 0.481 / 0.909 (10) | 0.340 / 0.935 (10) | 0.475 / 0.979 (10) |
| DPMarkov | 0.189 / 0.532 (10) | 0.267 / 0.615 (10) | 0.375 / 0.808 (10) | 0.332 / 0.948 (10) | 0.494 / 0.963 (10) |
| LDPTrace | 0.443 / 0.797 (10) | 0.498 / 0.817 (10) | 0.547 / 0.912 (10) | 0.439 / 0.940 (10) | 0.554 / 0.972 (10) |
| PrivTrace_default | 0.191 / 0.528 (10) | 0.252 / 0.614 (10) | 0.589 / 0.970 (10) | 0.388 / 0.954 (10) | 0.698 / 0.994 (10) |
| PrivTrace_fixedL1 | 0.189 / 0.528 (10) | 0.250 / 0.609 (10) | 0.557 / 0.934 (10) | 0.360 / 0.941 (10) | 0.452 / 0.957 (10) |
| PrivTrace_tuned | 0.190 / 0.533 (10) | 0.248 / 0.608 (10) | 0.583 / 0.971 (10) | 0.390 / 0.955 (10) | 0.710 / 0.997 (10) |
| TrajPE:primary | 0.083 / 0.284 (10) | 0.105 / 0.385 (10) | 0.238 / 0.553 (10) | 0.322 / 0.829 (10) | 0.206 / 0.700 (10) |

## eps0  (density / trip)

| method | stockholm | austin | sf | la | beijing |
|---|---|---|---|---|---|
| TrajPE:floor | 0.013 / 0.117 (10) | 0.009 / 0.112 (10) | 0.052 / 0.245 (10) | 0.125 / 0.508 (10) | 0.093 / 0.423 (10) |
| TrajPE:prioronly | 0.068 / 0.332 (10) | 0.080 / 0.376 (10) | 0.166 / 0.526 (10) | 0.204 / 0.713 (10) | 0.285 / 0.783 (10) |
| TrajPE:prioronly_fam_claude_1 | 0.074 / 0.365 (10) | 0.121 / 0.448 (10) | 0.184 / 0.581 (10) | 0.233 / 0.767 (10) | 0.226 / 0.742 (10) |
| TrajPE:prioronly_fam_deepseek_1 | 0.145 / 0.415 (10) | 0.104 / 0.402 (10) | 0.213 / 0.579 (10) | 0.287 / 0.751 (10) | 0.443 / 0.874 (10) |
| TrajPE:prioronly_fam_gemini_1 | 0.069 / 0.361 (10) | 0.094 / 0.424 (10) | 0.174 / 0.529 (10) | 0.202 / 0.724 (10) | 0.250 / 0.708 (10) |
| TrajPE:prioronly_hidden_claude | 0.246 / 0.583 (10) | 0.389 / 0.674 (10) | 0.477 / 0.749 (10) | 0.412 / 0.813 (10) | 0.503 / 0.925 (10) |
| TrajPE:prioronly_hidden_deepseek | 0.560 / 0.839 (10) | 0.618 / 0.829 (10) | 0.671 / 0.892 (10) | 0.424 / 0.832 (10) | 0.620 / 0.930 (10) |
| TrajPE:prioronly_hidden_gemini | 0.187 / 0.485 (10) | 0.266 / 0.563 (10) | 0.451 / 0.713 (10) | 0.492 / 0.786 (10) | 0.558 / 0.864 (10) |
| TrajPE:prioronly_raw_primary | 0.092 / 0.419 (10) | 0.087 / 0.452 (10) | 0.156 / 0.534 (10) | 0.206 / 0.724 (10) | 0.299 / 0.751 (10) |
| TrajPE:prioronly_swap | 0.252 / 0.484 (10) | 0.252 / 0.526 (10) | 0.591 / 0.814 (10) | 0.585 / 0.875 (10) |  |

## Secondary family (eps 1, Traj-PE vs PrivTrace fixed L1, two-sided, Holm over 50 tests)

Significant: 44; Traj-PE better in 38, PrivTrace better in 6.

- austin density40_jsd: better TrajPE, Holm p 2.8e-16
- austin density_shift_jsd: better TrajPE, Holm p 1e-12
- austin diameter_jsd: better TrajPE, Holm p 3.8e-08
- austin freqpat_f1_higher_better: better TrajPE, Holm p 2.2e-09
- austin length_jsd: better TrajPE, Holm p 0.0033
- austin nextcell_top5_higher_better: better TrajPE, Holm p 1.7e-11
- austin npoints_jsd: better PrivTrace, Holm p 1.8e-06
- austin range_err: better TrajPE, Holm p 1.3e-27
- austin rare_recall_higher_better: better PrivTrace, Holm p 1.4e-27
- austin transition_jsd: better TrajPE, Holm p 3e-12
- beijing density40_jsd: better TrajPE, Holm p 1.2e-07
- beijing density_shift_jsd: better TrajPE, Holm p 3.7e-06
- beijing diameter_jsd: better TrajPE, Holm p 0.95
- beijing freqpat_f1_higher_better: better TrajPE, Holm p 9.4e-08
- beijing length_jsd: better TrajPE, Holm p 0.53
- beijing nextcell_top5_higher_better: better TrajPE, Holm p 1.8e-09
- beijing npoints_jsd: better TrajPE, Holm p 0.0011
- beijing range_err: better TrajPE, Holm p 0.1
- beijing rare_recall_higher_better: better PrivTrace, Holm p 0.092
- beijing transition_jsd: better TrajPE, Holm p 4.3e-11
- la density40_jsd: better TrajPE, Holm p 2.9e-13
- la density_shift_jsd: better TrajPE, Holm p 2.1e-09
- la diameter_jsd: better TrajPE, Holm p 0.6
- la freqpat_f1_higher_better: better TrajPE, Holm p 2.8e-09
- la length_jsd: better TrajPE, Holm p 0.0037
- la nextcell_top5_higher_better: better TrajPE, Holm p 1.6e-08
- la npoints_jsd: better PrivTrace, Holm p 1.1e-13
- la range_err: better TrajPE, Holm p 4.6e-07
- la rare_recall_higher_better: better TrajPE, Holm p 0.00016
- la transition_jsd: better TrajPE, Holm p 1.4e-09
- sf density40_jsd: better TrajPE, Holm p 1e-13
- sf density_shift_jsd: better TrajPE, Holm p 7.9e-14
- sf diameter_jsd: better TrajPE, Holm p 1.4e-05
- sf freqpat_f1_higher_better: better TrajPE, Holm p 2.8e-12
- sf length_jsd: better TrajPE, Holm p 0.0017
- sf nextcell_top5_higher_better: better TrajPE, Holm p 2.7e-33
- sf npoints_jsd: better PrivTrace, Holm p 5.1e-18
- sf range_err: better TrajPE, Holm p 1.6e-11
- sf rare_recall_higher_better: better TrajPE, Holm p 0.64
- sf transition_jsd: better TrajPE, Holm p 2.2e-09
- stockholm density40_jsd: better TrajPE, Holm p 4.8e-15
- stockholm density_shift_jsd: better TrajPE, Holm p 9.9e-12
- stockholm diameter_jsd: better TrajPE, Holm p 2.9e-06
- stockholm freqpat_f1_higher_better: better TrajPE, Holm p 9.7e-11
- stockholm length_jsd: better TrajPE, Holm p 0.00064
- stockholm nextcell_top5_higher_better: better TrajPE, Holm p 1.5e-32
- stockholm npoints_jsd: better PrivTrace, Holm p 4.7e-06
- stockholm range_err: better TrajPE, Holm p 7.9e-14
- stockholm rare_recall_higher_better: better PrivTrace, Holm p 1.3e-42
- stockholm transition_jsd: better TrajPE, Holm p 7.7e-12
