% Regenerate values of Tables 1 and 2 of Ramos-de-Miguel, Falcon-Gonzalez & Ramos-Macias,
% "Analysis of Neural Interface When Using Modiolar Electrode Stimulation ...",
% J. Clin. Med. 10(17): 3962 (2021), https://doi.org/10.3390/jcm10173962, from MATLAB's default
% random stream. Runs in MATLAB and in GNU Octave.
%
% z = randn(162, 1) after rng('default') is read in order; each column (or part of a column) is a
% window of it, printed as floor(a + b*z) or round(a + b*z) (to 1 decimal for the TIM volume).
% The windows are the same as in replay.py (stream positions are 0-based there, 1-based here).
%
% MATLAB: rng('default'); randn is MATLAB's own. Octave's randn is a different algorithm, so there
% the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is
% loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 162;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% id, file, column, first subject, last subject, stream offset (0-based), a, b, decimals, rule
B = {
  'B1', 'table2.csv', 'Pupil Dilatation (%)',              1, 12,  42, 26, 8,  0, 'floor';
  'B2', 'table1.csv', 'Prosthesis Use(Month)',            1, 24,  53, 30, 12, 0, 'floor';
  'B3', 'table1.csv', 'Preop. Deafness Duration (Years)', 1, 12, 101,  7, 3,  0, 'round';
  'B4', 'table2.csv', 'Pupil Dilatation (%)',            13, 24, 103, 14, 6,  0, 'floor';
  'B5', 'table1.csv', 'Preop. Deafness Duration (Years)', 13, 24, 114,  7, 3,  0, 'floor';
  'B6', 'table2.csv', 'Volume under TIM Surface',         1, 24, 138, 46, 2,  1, 'floor';
};
% cells inside the windows that are expected not to reproduce: file, column, subject
X = {
  'table1.csv', 'Preop. Deafness Duration (Years)',  4;
  'table2.csv', 'Pupil Dilatation (%)',             13;
  'table2.csv', 'Pupil Dilatation (%)',             24;
  'table1.csv', 'Preop. Deafness Duration (Years)', 13;
  'table1.csv', 'Preop. Deafness Duration (Years)', 14;
  'table1.csv', 'Preop. Deafness Duration (Years)', 24;
  'table2.csv', 'Volume under TIM Surface',         16;
};

nok = 0; nclaim = 0; nbad = 0; unexpected = 0;
for r = 1:size(B, 1)
  [bid, fn, col, s0, s1, off, a, b, dec, rule] = B{r, :};
  pub = read_col(fn, col);
  nb = 0;
  for s = s0:s1
    g = a + b * z(off + s - s0 + 1);
    sc = 10^dec;
    if strcmp(rule, 'floor'), p = floor(g * sc + 1e-9) / sc; else, p = round(g * sc) / sc; end
    ok = abs(p - pub(s)) < 0.5 / sc * 1e-6;
    expected_bad = false;
    for k = 1:size(X, 1)
      if strcmp(X{k, 1}, fn) && strcmp(X{k, 2}, col) && X{k, 3} == s, expected_bad = true; end
    end
    if ok && ~expected_bad, nok = nok + 1; nclaim = nclaim + 1;
    elseif ~ok && expected_bad, nb = nb + 1; nbad = nbad + 1;
    else, unexpected = unexpected + 1; end
  end
  printf('%s: %s S%d-S%d, %s(%g + %g*z): %d of %d cells (%d expected misses)\n', bid, col, s0, s1, ...
         rule, a, b, (s1 - s0 + 1) - nb, s1 - s0 + 1, nb);
end
if unexpected > 0
  printf('\n0 of %d claimed cells accepted (%d unexpected differences).\n', nclaim, unexpected);
else
  printf('\n%d of %d claimed cells reproduced exactly at their printed precision (%d expected misses listed).\n', ...
         nok, nclaim, nbad);
end
