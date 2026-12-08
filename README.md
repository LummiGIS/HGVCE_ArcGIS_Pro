# HGVCE_ArcGIS_Pro
Valley Bottom Classification (including Break-in-Slope (BiS), Q100 flood level, and
hillslope steepness calculators)
Description: This model classifies the valley bottoms and hillslopes at stream-segment scale in
        1. Evaluates the 100 year flood using a reach averaged Manning's equation algorithm.
        2. Selects the points of greatest concavity in the valley bottom or "Break-in-Slope"
        3. Clips the BiS layer by the Q100 layer leaving a geomorphically and hydrologically
           defined valley bottom
        4. Evaluates the slope of adjacent hillsides and categorizes each side of every segment
        5. Combines all the valley bottom and hillslope information to classify the characteristics
           of the fluvial riparian zone for each stream segment
The following files are required:
        1. A shapefile of all stream segments to be analyzed (with stream lines divided at junction
           nodes and at changes in average-slope class)  NOTE: these must come from a DEM, not
            bluelines
        2. The filled-DEM that was the source of the stream delineation
        3. An estimated Manning's roughness value

Updated for: ArcGIS Pro & Python 3 (Pure native file I/O, no CSV library dependency)


Updated script by Julian Scott written for arcpy 2.7 to Pro 3.6


Sometimes at line 856 (or sometimes later in the script) the code will throw an error claiming in cannot delete a raster file.  
This is odd because it is trying to save raster files when it returns this error.
I added a 20 second pause at line 824 and this will (mostly) allow the code to run on a 70 part stream segment portion of the
test data without returning the error, but not always.  I assume this is just another example of poor quality Esri software since
the error does not match the code.
