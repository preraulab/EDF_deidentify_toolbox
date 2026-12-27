import os
import shutil


def edf_deidentify(path, save_dir=None, overwrite=False):
    """ Deidentifies a given edf file (removes patient info and recording info) and saves deidentified EDF

    :param path: (str) path to edf file to be deidentified
    :param save_dir: (str) directory to save deidentified copy of edf (default is directory of edf file)
    :param overwrite: (bool) replace the edf file given with the deidentified file (default = False) (Note: if True,
                      ignores save_dir)

    :return: None
    
    Usage:
        edf_deidentiy(path)
        edf_deidentify(path, save_dir)
        edf_deidentfy(path, save_dir, overwrite)
    
    Copyright 2021 Michael J. Prerau Laboratory. - http://www.sleepEEG.org
    Author: Michael J. Prerau, Ph.D.
    
    Last modified 02/12/2021
    """

    # If no save_dir provided, use dir of edf file
    if save_dir is None:
        save_dir = os.path.dirname(path)
    else:  # check if save_dir is valid
        if not os.path.isdir(save_dir):
            raise Exception("Invalid save_dir path: " + save_dir)

    # Check if invalid file
    if not os.path.isfile(path):
        raise Exception("Invalid file: " + path)

    # Replacing the BDF version marker would make readers interpret
    # 24-bit samples as 16-bit EDF samples.
    with open(path, 'rb') as source:
        if source.read(1) == b'\xff':
            raise ValueError('BDF files are not supported. Expected an EDF file.')

    # Copy file to new name
    if not overwrite:
        path_new = save_dir + '/' + os.path.basename(path)[0:-4] + '_deidentified.edf'
        shutil.copy(path, path_new)
        path = path_new

    # Update only the fixed-width header fields, leaving the samples intact.
    with open(path, 'r+b') as f:
        f.write(b'0       ')
        f.write(b'X X X X'.ljust(80))
        f.write(b'Startdate X X X X'.ljust(80))
        f.write(b'01.01.01')
