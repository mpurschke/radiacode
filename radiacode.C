#include <iostream>
#include <string>
#include <vector>
#include <cstdlib>

#include "TDOMParser.h"
#include "TXMLDocument.h"
#include "TXMLNode.h"
#include "TH1D.h"
#include "TCanvas.h"

using namespace std;

static TGraph * grx;

TGraph * get_TGraph()
{
  return grx;
}

// a convenient "find" helper function to look for a name in the XML
static TXMLNode* FindChild(TXMLNode* parent, const char* name)
{
    if (!parent) return nullptr;

    for (TXMLNode* c = parent->GetChildren(); c; c = c->GetNextNode()) {
        if (c->GetNodeType() == TXMLNode::kXMLElementNode &&
            std::string(c->GetNodeName()) == name) {
            return c;
        }
    }
    return nullptr;
}

// getting the text of a node as a std::string
static std::string GetText(TXMLNode* node)
{
    if (!node) return {};
    const char* t = node->GetText();
    return t ? t : "";
}

// and converting the text as a double
static double GetDouble(TXMLNode* node)
{
    return std::atof(GetText(node).c_str());
}



int radiacode(const char *filename)
{


    TDOMParser parser;
    parser.SetValidate(kFALSE);

    if (parser.ParseFile(filename) < 0)
      {
        std::cerr << "Parse failed" << endl;
        return 1;
      }

    TXMLDocument* doc = parser.GetXMLDocument();

    // all data are contained in the ResultDataFile container
    TXMLNode* root = doc->GetRootNode();  // ResultDataFile

    // and one more encapsulation in "ResultDataList"
    TXMLNode* resultList = FindChild(root, "ResultDataList");


    TXMLNode* resultData = FindChild(resultList, "ResultData");
    TXMLNode* eSpec      = FindChild(resultData, "EnergySpectrum");

    if (!eSpec)
      {
        std::cerr << "Could not find EnergySpectrum\n";
        return 1;
    }

    //  and finally, in "EnergySpectrum",  we have what we really want to know,
    //  such as the energy spectrum, life time, etc etc (not sure why so much encapsulation - oh well). 

    const int nchan = std::atoi(GetText(FindChild(eSpec, "NumberOfChannels")).c_str());
    double liveTime = GetDouble(FindChild(eSpec, "LiveTime"));
    double measTime = GetDouble(FindChild(eSpec, "MeasurementTime"));

    std::cout << "Channels      : " << nchan << "\n";
    std::cout << "Live time     : " << liveTime << "\n";
    std::cout << "Measurement   : " << measTime << "\n";

    // We make a vector (which will have 3 elements) with the Energy calibration coefficients
    std::vector<double> coeff;
    TXMLNode* calib = FindChild(eSpec, "EnergyCalibration");
    if (calib)
      {
        TXMLNode* coeffs = FindChild(calib, "Coefficients");
        if (coeffs)
	  {
            for (TXMLNode* c = coeffs->GetChildren(); c; c = c->GetNextNode())
	      {
                if (c->GetNodeType() == TXMLNode::kXMLElementNode &&
                    std::string(c->GetNodeName()) == "Coefficient")
		  {
		    coeff.push_back(std::atof(GetText(c).c_str()));
		  }
	      }
	  }
      }
    
    std::cout << "Calibration coefficients:";
    for (double x : coeff) std::cout << " " << x;
    std::cout << "\n";

    TXMLNode* spec = FindChild(eSpec, "Spectrum");
    if (!spec)
      {
        std::cerr << "Could not find Spectrum\n";
        return 1;
      }

    int bin = 0;
    float *x_vec = new float[nchan];
    float *y_vec = new float[nchan];
    
    for (TXMLNode* d = spec->GetChildren(); d; d = d->GetNextNode())
      {
        if (d->GetNodeType() != TXMLNode::kXMLElementNode) continue;
        if (std::string(d->GetNodeName()) != "DataPoint") continue;

	if ( bin >= nchan) break; // safety belt - we don't want to rely on the value from the xml entirely

        double counts = std::atof(GetText(d).c_str());
	
	// apply the energy calibration to the x axis
	x_vec[bin] = coeff[0] + bin*coeff[1] + bin*bin*coeff[2];
	y_vec[bin] = counts;
        ++bin;
      }
    // now we have 2 vectors; one with the x vaues and one with the y values
    // we now make a TGraph
    grx = new TGraph(nchan-1, x_vec, y_vec);
    grx->SetName("grx");
    grx->GetXaxis()->SetTitle("Energy (keV)");
    grx->GetYaxis()->SetTitle("Counts");
    grx->SetLineColor(kBlue);
    grx->SetLineWidth(2);
    
    // now we give the display a proper title that indicates the xml file
    std::string title = "Radiacode ";
    title += filename;
    grx->SetTitle(title.c_str());

    TCanvas* c = new TCanvas("c", "Radiacode", 1000, 600);
    c->SetLogy();
    c->SetGrid();
    grx->Draw();
    c->Update();

    return 0;
}
