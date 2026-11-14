% Regenerate the values of sheet FigS3e that equal draws of MATLAB's default normal generator.
%   rng(0); z = randn(1000,1);
%   HL: x = 0.01438862 + 0.00141454*z(p+1);  HO: x = 0.00794265 + (0.00141454/4)*z(p+1);
%   (for part of the female HL column the scale is 0.00141454/2);  published = round(x, 6)
% Runs in MATLAB. GNU Octave's randn is a different generator, so under Octave the stream is read
% from matlab_randn_rng0.csv (the MATLAB randn values written once from MATLAB); the comparison
% below is the same. Only the cells reproduced at the printed precision are counted here;
% replay.py also writes the integer-offset cells (compare_offset.csv).
sigma = 0.00141454; mu_HL = 0.01438862; mu_HO = 0.00794265; tol = 5e-7 + 1e-12;
minhits = 8; maxgap = 6;
data = dlmread('Nature-Communications-2021-PMC7935989-10.1038--s41467-021-21744-w-serum-bile-acid-levels.csv', ',', 1, 0);
stream = dlmread('matlab_randn_rng0.csv', ',', 1, 1);
if exist('OCTAVE_VERSION', 'builtin')
    z = stream;
    disp('Octave: randn is not MATLAB''s, using the MATLAB stream from matlab_randn_rng0.csv');
else
    rng(0); z = randn(1000, 1);
    if max(abs(z - stream)) > 1e-12
        error('randn(1000,1) after rng(0) differs from matlab_randn_rng0.csv');
    end
    disp('MATLAB: rng(0); randn(1000,1) equals matlab_randn_rng0.csv');
end
% column in the csv (1 = sheet_row), group mean, stream shift, sigma divisor, name
recipes = {5, mu_HL, -26, 1, 'male_HL'; 8, mu_HL, 59, 1, 'female_HL'; 8, mu_HL, 146, 2, 'female_HL'; ...
           6, mu_HO, 557, 4, 'male_HO'; 9, mu_HO, 486, 4, 'female_HO'; 9, mu_HO, 786, 4, 'female_HO'};
total = 0;
for r = 1:size(recipes, 1)
    col = data(:, recipes{r, 1});
    vals = col(col ~= 0);
    n = numel(vals);
    hit = false(n, 1);
    for i = 1:n
        p = (i - 1) + recipes{r, 3};          % 0-based stream position
        if p >= 0 && p < numel(z)
            g = recipes{r, 2} + (sigma / recipes{r, 4}) * z(p + 1);
            hit(i) = abs(vals(i) - g) <= tol;
        end
    end
    idx = find(hit);
    count = 0; cur = [];
    for k = 1:numel(idx)
        if ~isempty(cur) && idx(k) - cur(end) - 1 > maxgap
            if numel(cur) >= minhits, count = count + numel(cur); end
            cur = [];
        end
        cur(end + 1) = idx(k);
    end
    if numel(cur) >= minhits, count = count + numel(cur); end
    fprintf('  %s (shift %d, sigma/%d): %d cells reproduced\n', recipes{r, 5}, recipes{r, 3}, recipes{r, 4}, count);
    total = total + count;
end
expected = 441;
if total ~= expected
    error('%d cells reproduced, expected %d', total, expected);
end
fprintf('%d of %d cells reproduced at the printed precision (6 decimals)\n', total, expected);
