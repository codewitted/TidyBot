import cv2
import numpy as np

class TidyPerception:
    """
    Encapsulates OpenCV logic for the TidyBot.
    Separating this makes the code easier to test without ROS.
    """
    def __init__(self, thresholds):
        self.thresholds = thresholds

    def get_mask(self, hsv_img, color_name):
        """Returns a binary mask for a specific color."""
        lower = np.array(self.thresholds[color_name]['min'])
        upper = np.array(self.thresholds[color_name]['max'])
        mask = cv2.inRange(hsv_img, lower, upper)
        # Morphological opening to remove noise
        kernel = np.ones((5,5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        return mask

    def find_target(self, hsv_img, target_color, patch_color=None):
        """
        Finds the largest object of target_color. 
        If patch_color is provided, it checks if the object is 'on' the patch.
        """
        obj_mask = self.get_mask(hsv_img, target_color)
        
        # If we are doing Level 2, we need to check the patch
        if patch_color:
            patch_mask = self.get_mask(hsv_img, patch_color)
            # Bitwise AND to find objects overlapping with the patch
            combined_mask = cv2.bitwise_and(obj_mask, patch_mask)
        else:
            combined_mask = obj_mask

        contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            return None

        # Get largest contour
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) < 500: # Minimum size threshold
            return None

        M = cv2.moments(largest)
        if M['m00'] == 0: return None
        
        cx = int(M['m10'] / M['m00'])
        cy = int(M['m01'] / M['m00'])
        
        return (cx, cy, cv2.contourArea(largest))
