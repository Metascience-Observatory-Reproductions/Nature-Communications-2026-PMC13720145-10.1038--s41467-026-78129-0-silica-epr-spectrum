% Regenerate the EPR spectrum in sheet "Figure S19" of the Source Data workbook
% (41467_2026_78129_MOESM5_ESM.xlsx) of Yuan et al., Nature Communications 17: 11256 (2026),
% https://doi.org/10.1038/s41467-026-78129-0, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0); z = randn(12300, 1);            draws z(11277:12300) are used, one per field point
%   B = linspace(3460, 3560, 1024);  B0 = B(567);  w = 2.2252*sqrt(3)/2;  u = (B - B0)/w
%   I = -A*u./(1+u.^2).^2 + s*z             A = 38647.318082, s = 812.0703873692
%   written with '%.6f', then rounded half away from zero to 5 decimals (columns A and B);
%   column D is the intensity at 5 significant digits.
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

nz = 12300;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
fprintf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

A = 38647.318082;
s = 812.0703873692;
B = linspace(3460, 3560, 1024)';
w = 2.2252 * sqrt(3) / 2;
u = (B - B(567)) / w;
I = -A * u ./ (1 + u.^2).^2 + s * z(11277:12300);

D = dlmread('figure_S19_source_data.csv', ',', 1, 0);   % point, A_row, field, intensity, C_row, g, column D
n = 1024;
ok_f = 0; ok_i = 0; ok_d = 0;
for j = 1:n
  % field and intensity written with '%.6f', then rounded half away from zero to 5 decimals
  % (integers in units of 1e-5)
  n6 = round(str2double(sprintf('%.6f', B(j))) * 1e6);
  f5 = sign(n6) * floor((abs(n6) + 5) / 10);
  n6 = round(str2double(sprintf('%.6f', I(j))) * 1e6);
  i5 = sign(n6) * floor((abs(n6) + 5) / 10);
  % column D: the 5-decimal intensity rounded half away from zero to 5 significant digits
  a = abs(i5);
  drop = numel(sprintf('%d', a)) - 5;
  if drop > 0
    a = floor((a + 5 * 10^(drop - 1)) / 10^drop) * 10^drop;
  end
  d5 = sign(i5) * a;
  ok_f = ok_f + (f5 == round(D(j, 3) * 1e5));
  ok_i = ok_i + (i5 == round(D(j, 4) * 1e5));
  ok_d = ok_d + (d5 == round(D(j, 7) * 1e5));
end
fprintf('Magnetic field (column A): %d of %d reproduced\n', ok_f, n);
fprintf('Intensity (column B): %d of %d reproduced\n', ok_i, n);
fprintf('Intensity (column D): %d of %d reproduced\n', ok_d, n);
fprintf('\n%d of %d cells reproduced (columns A, B and D of sheet Figure S19).\n', ok_f + ok_i + ok_d, 3 * n);
