
import mne
import numpy as np

class EEGSubject:
    """Contains internal variables that store each segment of the EEG data and the 
    raw data itself, contains methods to filter the data, artifact detect/remove, plot the raw data,
    get PSD for individual segment, compare PSDs between segments, get and compare ERPs within and across segments,
    plot topographs of alpha,beta, theta et.c waves
    """


    def __init__(self, input_data_path):
        self.raw = None
        self.filtered = None
        self.eyes_open = None
        self.eyes_closed = None
        self.social_inclusion = None
        self.social_exclusion = None
        self.gonogo = None
        self.tiktok = None
        self.free_social_media_use = None

        self._obtain_raw_and_filtered(input_data_path)

        montage = mne.channels.make_standard_montage("standard_1020")
        self.filtered.set_montage(montage)
        self.raw.set_montage(montage)


    def _obtain_raw_and_filtered(self, filepath):
        """Populate self.raw with MNE raw object of """

        self.raw = mne.io.read_raw_ant(filepath, preload=True, verbose=False)
        self.raw.set_eeg_reference(ref_channels='average')


        self.filtered = self.raw.copy()
        self.filtered.filter(0.1, 40.)
        freqs = (50, 100, 150, 200, 250)
        self.filtered.notch_filter(freqs=freqs)
        print(self.filtered)



    def plot_section(self, input_section):
        input_section.plot(n_channels=30, duration=10, scalings="auto")


    def plot_raw(self):
        self.raw.plot(n_channels=30, duration=10, scalings="auto")



    def plot_filtered(self):
        self.filtered.plot(n_channels=30, duration=10, scalings="auto")


    def plot_PSD_topomap(self, input_raw: mne.io.BaseRaw):

        spectrum = input_raw.compute_psd(fmax=40,exclude="bads")
        spectrum.plot_topomap(dB = False)
    

    def plot_difference_topomap(self, baseline: mne.io.BaseRaw, comparison: mne.io.BaseRaw):
        """Plot a topomap of PSD differences, where the first input is a baseline, and second a comparison.
        The output map therefore shows how much activity has increased or decreased going from the first to the second.
        A positive value therefore means that input 2 is higher than input 1"""

        # eps = np.finfo(float).eps

        spectrum1 = baseline.compute_psd(fmax=40, exclude="bads")
        spectrum2 = comparison.compute_psd(fmax=40, exclude="bads")


        data1 = spectrum1.get_data(exclude="bads")

        data2 = spectrum2.get_data(exclude="bads")


        # data1_db = 10 * np.log10(np.maximum(data1, eps))
        # data2_db = 10 * np.log10(np.maximum(data2, eps))

        # difference_data = data2_db-data1_db
        difference_data = data2 - data1

        diff = spectrum2.copy()

        diff._data = difference_data

        diff.plot_topomap(dB = False)

        




    def old_plot_PSD_difference_topomap(self, first_section: mne.io.BaseRaw, second_section: mne.io.BaseRaw):
        
        spectrum1 = first_section.compute_psd(fmax=40)
        spectrum2 = second_section.compute_psd(fmax=40)
        


        # Collapse frequency dimension → mean power per channel
        p1 = spectrum1.get_data(picks="data").mean(axis=1)
        p2 = spectrum2.get_data(picks="data").mean(axis=1)

        # Optional conversion to dB

        p1 = 10 * np.log10(p1)
        p2 = 10 * np.log10(p2)

        diff = p2 - p1  # condition – baseline

        psd_diff = spectrum2.copy()
        psd_diff._data = diff

        # spectrum1 = 10 * np.log10(spectrum1)
        # spectrum2 = 10 * np.log10(spectrum2)
        psd_diff.plot_topomap()

        mne.combine_evoked()

        a = 3





    def plot_PSD(self, input_raw):
        spectrum = input_raw.compute_psd(fmax=40)
        return spectrum.plot(average=True, picks="data", exclude="bads", amplitude=False)



    def _gonogo_helper(self, code_list:list[int]):
        
        # In the raw object, we have annotations which have descriptions. The descriptions are the codes as strings, like "32"
        # and here we're just mapping them together with their integer forms
        event_id = {str(code): code for code in code_list}

        # events will be a list of lists here. Each sublist represents one event happening, and will have the form
        # [<index in self.filtered>, 0, <mapping from annotation description to code int using event_id dictionary>]
        events, _ = mne.events_from_annotations(self.filtered, event_id=event_id)


        # convert samples to seconds relative to raw time=0
        sfreq = self.filtered.info["sfreq"]
        first_samp = self.filtered.first_samp  # in native samples from file

        start_samp1 = events[0][0]
        stop_samp1 = events[139][0]

        tmin1 = (start_samp1 - first_samp) / sfreq
        tmax1 = (stop_samp1  - first_samp) / sfreq

        first_half = self.filtered.copy().crop(tmin=tmin1, tmax=tmax1).load_data()

        start_samp2 = events[140][0]
        stop_samp2 = events[-1][0]

        tmin2 = (start_samp2 - first_samp) / sfreq
        tmax2 = (stop_samp2  - first_samp) / sfreq

        second_half = self.filtered.copy().crop(tmin=tmin2, tmax=tmax2).load_data()

        return mne.concatenate_raws([first_half, second_half])



    def _get_eeg_from_code_list(self, code_list:list[int]):
        ""
        
        # In the raw object, we have annotations which have descriptions. The descriptions are the codes as strings, like "32"
        # and here we're just mapping them together with their integer forms
        event_id = {str(code): code for code in code_list}

        # events will be a list of lists here. Each sublist represents one event happening, and will have the form
        # [<index in self.filtered>, 0, <mapping from annotation description to code int using event_id dictionary>]
        events, _ = mne.events_from_annotations(self.filtered, event_id=event_id)

        start_samp = events[0][0]
        stop_samp = events[-1][0]

        # convert samples to seconds relative to raw time=0
        sfreq = self.filtered.info["sfreq"]
        first_samp = self.filtered.first_samp  # in native samples from file

        tmin = (start_samp - first_samp) / sfreq
        tmax = (stop_samp  - first_samp) / sfreq

        return tmin, tmax


    



    def _get_eeg_between_codes(self, start_code:int, end_code: int):


        # In the raw object, we have annotations which have descriptions. The descriptions are the codes as strings, like "32"
        # and here we're just mapping them together with their integer forms
        event_id = {
            str(start_code): start_code,
            str(end_code): end_code
        }
        
        # events will be a list of lists here. Each sublist represents one event happening, and will have the form
        # [<index in self.filtered>, 0, <mapping from annotation description to code int using event_id dictionary>]
        events, _ = mne.events_from_annotations(self.filtered, event_id=event_id)

        # samples where these events occur
        start_samps = events[events[:, 2] == start_code][:, 0]
        stop_samps  = events[events[:, 2] == end_code][:, 0]

        if len(start_samps) == 0 or len(stop_samps) == 0:
            raise RuntimeError("Could not find both start and stop event codes.")
        
        # choose the first START with the first subsequent STOP
        start_samp = start_samps[0]
        stop_samp_candidates = stop_samps[stop_samps > start_samp]
        if len(stop_samp_candidates) == 0:
            raise RuntimeError("No STOP event occurs after the START event.")
        stop_samp = stop_samp_candidates[0]

        # convert samples to seconds relative to raw time=0
        sfreq = self.filtered.info["sfreq"]
        first_samp = self.filtered.first_samp  # in native samples from file

        tmin = (start_samp - first_samp) / sfreq
        tmax = (stop_samp  - first_samp) / sfreq

        return tmin, tmax



    def populate_all(self):

        self.populate_eyes_open()
        self.populate_eyes_closed()
        self.populate_social_inclusion()
        self.populate_social_exclusion()
        self.populate_gonogo()
        self.populate_tiktok()
        self.populate_free_social_media_use()

        print("Successfully ran all populate methods")



    def populate_eyes_open(self):

        tmin, tmax = self._get_eeg_between_codes(31,32)

        self.eyes_open = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()





    def populate_eyes_closed(self):


        tmin, tmax = self._get_eeg_between_codes(33,34)

        self.eyes_closed = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()



    def populate_social_inclusion(self):

        tmin, tmax = self._get_eeg_from_code_list([112,113,121,123,131,132])

        self.social_inclusion = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()

    
    def populate_social_exclusion(self):

        tmin, tmax = self._get_eeg_from_code_list([212,213,221,223,231,232])

        self.social_exclusion = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()


    def populate_free_social_media_use(self):

        if "91" in self.filtered.annotations.description:
            tmin, tmax = self._get_eeg_between_codes(91, 92)
            self.free_social_media_use = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()
        else:
            print("Subject did not do free social media use")


    def populate_gonogo(self):

        self.gonogo = self._gonogo_helper([60,61,70,71])


    def populate_tiktok(self):

        tmin, tmax = self._get_eeg_from_code_list([170,171,172,173,174])
        self.tiktok = self.filtered.copy().crop(tmin=tmin, tmax=tmax).load_data()