% Regenerate Table 2 (SI, JI, SE, SP; patients 1-30) of Ghelich Oghli, Dehlaghi, Zadeh, Fallahi &
% Pooyan, "Right Ventricle Functional Parameters Estimation in Arrhythmogenic Right Ventricular
% Dysplasia Using a Robust Shape Based Deformable Model", J Med Signals Sens 4(3): 211-222 (2014),
% from MATLAB's default random stream.  Runs in MATLAB and in GNU Octave.
%
% z = randn(1021, 1) after rng('default'); each column is a block of 30 consecutive draws,
% a + b*z, printed to 4 decimals.  Stream positions are 0-based in replay.py, 1-based here.
%
% MATLAB: rng('default'); randn is MATLAB's own.  Octave's randn is a different algorithm, so there
% the same Mersenne Twister state (mt19937_seed5489_state.txt: 624 words, then a position line) is
% loaded into zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 1021;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% column, first draw (1-based), a, b
B = {'SI', 902, 87.01, 2.8; 'JI', 932, 83.22, 4.1; 'SE', 962, 92.76, 5.1; 'SP', 992, 89.14, 3.7};

fid = fopen('PMC4187356-table2-segmentation.csv'); fgetl(fid);
pub = zeros(30, 4);
for i = 1:30
  p = strsplit(fgetl(fid), ',');
  pub(i, :) = str2double(p(2:5));
end
fclose(fid);

ngood = 0; nall = 0; worst = 0;
for c = 1:4
  g = B{c, 3} + B{c, 4} * z(B{c, 2} : B{c, 2} + 29);
  worst = max(worst, max(abs(pub(:, c) - g)));
  ok = abs(floor(g * 1e4 + 0.5) / 1e4 - pub(:, c)) < 0.5e-4 * 1e-6;
  ngood = ngood + sum(ok);
  nall = nall + 30;
end
printf('largest |published - generated| = %.2e\n', worst);
printf('%d of %d cells reproduced exactly at their printed precision (4 decimals)\n', ngood, nall);
if ngood ~= nall, exit(1); end
