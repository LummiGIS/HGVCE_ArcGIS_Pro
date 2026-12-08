# HGVCE_ArcGIS_Pro
Valley Bottom Classification (including Break-in-Slope (BiS), Q100 flood level, and<br>
hillslope steepness calculators)<br>
Description: This model classifies the valley bottoms and hillslopes at stream-segment scale.<br>
        1. Evaluates the 100 year flood using a reach averaged Manning's equation algorithm.<br>
        2. Selects the points of greatest concavity in the valley bottom or "Break-in-Slope".<br>
        3. Clips the BiS layer by the Q100 layer leaving a geomorphically and hydrologically<br>
           defined valley bottom.<br>
        4. Evaluates the slope of adjacent hillsides and categorizes each side of every segment.<br>
        5. Combines all the valley bottom and hillslope information to classify the characteristics<br>
           of the fluvial riparian zone for each stream segment.<br>
The following files are required:<br>
        1. A shapefile of all stream segments to be analyzed (with stream lines divided at junction<br>
           nodes and at changes in average-slope class)  NOTE: these must come from a DEM, not<br>
            bluelines.<br>
        2. The filled-DEM that was the source of the stream delineation.<br>
        3. An estimated Manning's roughness value.<br>

Original script created By:   Daniel W Baker<br>
              With the assistance of:<br>
                  Eric Carlson<br>
                  Brian Bledsoe<br>
                  Thomas Flowe<br>
Updated for: ArcGIS Pro & Python 3 with the default (locked) ArcGIS Pro 3.6 Python environment by Gerry Gabrisch.<br><br>

Using modifications of:<br>
      http://forums.esri.com/Thread.asp?c=93&f=1728&t=191496&g=1 (adapted for shapefile loops)<br>
      http://arcscripts.esri.com/details.asp?dbid=15756 (adapted for stream extensions to split hillslopes)<br>
      CreateFeaturesFromTextFile (Python script built into ArcGIS 9.3) from 3/19/2010.<br><br>
      
**Sometimes at line 856 (or sometimes later in the script) the code will throw an error claiming in cannot delete a raster file at line XXX.
This is odd because it is trying to save raster files when it returns this error.
I added a 20 second pause at line 824 and this will (mostly) allow the code to run on a 70 part stream segment portion of the
test data without returning the error, but not always.  I assume this is just another example of poor quality Esri software since
the error does not match the code.**
