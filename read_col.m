function v = read_col(fn, colname)
% Numeric values of one column of a simple comma-separated file with a header row
% (rows whose first field starts with S are subjects S1, S2, ...). Works in MATLAB and Octave.
  fid = fopen(fn, 'r');
  hdr = strsplit(fgetl(fid), ',');
  j = find(strcmp(hdr, colname));
  v = [];
  while true
    ln = fgetl(fid);
    if ~ischar(ln), break; end
    f = strsplit(ln, ',');
    if numel(f{1}) > 1 && f{1}(1) == 'S'
      v(str2double(f{1}(2:end))) = str2double(f{j}); %#ok<AGROW>
    end
  end
  fclose(fid);
end
