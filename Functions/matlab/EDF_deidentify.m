%EDF_DEIDENTIFY  Deidentify EDF files
%
%   Usage:
%   Direct input:
%       EDF_deidentify() - Launches gui inputs
%       EDF_deidentify(filename, copy_file)
%
%   Input:
%       filename: string or cell of strings - filename(s) -- required
%       copy_file: logical - true: saves a copy of the file with
%       '-deidentified' tag, false: overwrites file (default: true)
% 
%    Copyright 2021 Michael J. Prerau Laboratory. - http://www.sleepEEG.org
%    Author: Michael J. Prerau, Ph.D.
%
%   Last modified 02/03/2021
%% ********************************************************************

function EDF_deidentify(filename, copy_file)
%Sets default to copy file
if nargin == 1
    copy_file = true;
end

%Check to see if any file has been given
if nargin == 0
    [filename, path] = uigetfile('*.*',...
        'Select EDF File(s)', ...
        'MultiSelect', 'on');
    answer = questdlg('Do you want to save a copy or overwrite?', ...
        'Deidentification Menu', ...
        'Save a Copy', 'Overwrite', 'Cancel', 'Cancel');
    
    switch answer
        case 'Save a Copy'
            copy_file = true;
        case 'Overwrite'
            answer2 = questdlg('Are you sure you want to overwrite? Original information will be lost.', ...
                'Deidentification Menu', ...
                'Yes (Overwrite)', 'Cancel', 'Cancel');
            
            if strcmpi(answer2,'Yes (Overwrite)')
                copy_file = false;
            else
                return;
            end
            
        otherwise
            return;
    end
    
else
    path = ''; %Blank path
end

%If a single file, wrap in cell to work with the loop
if ~iscell(filename)
    filename = {filename};
end

%Check the entire selection before copying or changing any files
for ii = 1:length(filename)
    filename_full = fullfile(path, filename{ii});
    
    if ~exist(filename_full,'file')
        error(['Invalid filename: ' filename_full]);
    end
    
    fid = fopen(filename_full, 'rb');
    if fid == -1
        error('EDF_deidentify:OpenFailed', 'Cannot open input file.');
    end
    first_byte = fread(fid, 1, 'uint8');
    fclose(fid);
    if isequal(first_byte, 255)
        error('EDF_deidentify:UnsupportedBDF', ...
            'BDF files are not supported. Select EDF files only.');
    end
end

for ii = 1:length(filename)
    filename_full = fullfile(path, filename{ii});
    if copy_file
        filename_new = [filename_full(1:end-4) '_deidentified.edf'];
        copyfile(filename_full, filename_new);
        
        deidentify(filename_new);
    else
        deidentify(filename_full);
    end
end

function deidentify(filename)
%Open the file to read/write without resetting it to an empty file
fid = fopen(filename, 'r+');

fprintf(fid, '%-8s', '0');   % Version must be 0
fprintf(fid, '%-80s', 'X X X X'); % Remove patient info
fprintf(fid,'%-80s', 'Startdate X X X X'); %Remove recording info
fprintf(fid, '%02i.%02i.%02i', 1,1,1); % Set date as 01.01.01

fclose(fid);
