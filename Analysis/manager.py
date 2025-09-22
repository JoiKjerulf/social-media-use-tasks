

from pathlib import Path
from eeg_subject import EEGSubject

class Manager:
    """Manages different EEGSubjects, has list of filepaths and has method to create EEGSubject
    for different data in the path list. If methods are needed that do the same thing to every subject
    and compare they should be done here """



    def __init__(self):
        
        self.file_paths = None
        self.get_paths()

        self.current_subject_number = None
        self.subject_dict = dict()




    def get_paths(self):
        paths = []

        i = 1

        cont = True

        while cont:
            
            current_path = Path("data") / f'2025_{i:02d}.cnt'
            if current_path.exists():
                paths.append(current_path)
                i += 1
            else:
                cont = False
        
        self.file_paths = paths


    def set_current_subject_number(self, input_number:int):
        self.current_subject_number = input_number




    def get_data_path_from_current_subject_number(self):

        return self.file_paths[self.current_subject_number-1]



    
    def add_current_subject_number_as_EEGSubject(self):

        self.subject_dict[self.current_subject_number] = EEGSubject(self.get_data_path_from_current_subject_number())
        

